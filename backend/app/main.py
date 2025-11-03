from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.loader import load_pdf_text, chunk_text
from utils.rag import VectorDB, AnswerGenerator
from app.database import init_db, get_db
from app.models import Conversation, Message
from app.schemas import (
    QuestionRequest,
    QuestionResponse,
    ConversationResponse,
    MessageResponse
)

app = FastAPI(
    title="Bhagavad Gita Chatbot API",
    description="RAG-based Q&A System for Bhagavad Gita",
    version="0.1.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add root endpoint
@app.get("/")
async def root():
    return {
        "status": "active",
        "service": "Bhagavad Gita Chatbot",
        "version": app.version
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Rest of your existing code below...
# Load and prepare data once at startup
@app.on_event("startup")
async def startup_event():
    global vector_db, answer_gen
    try:
        backend_dir = Path(__file__).parent.parent

        # Initialize ChromaDB
        chroma_dir = backend_dir / "chroma_db"
        vector_db = VectorDB(persist_directory=str(chroma_dir))

        # Check if we need to rebuild the index
        force_rebuild = os.getenv("FORCE_REBUILD_INDEX", "false").lower() == "true"

        if force_rebuild or not vector_db.collection_exists():
            print("🔄 Building vector index from PDF...")

            # 1. Load PDF
            pdf_path = backend_dir / "data" / "bhagavad_gita.pdf"
            text = load_pdf_text(pdf_path)

            # 2. Chunk text
            chunks = chunk_text(text)

            # 3. Create index
            vector_db.create_index(chunks, force_rebuild=force_rebuild)
        else:
            print("📚 Loading existing vector index...")
            # Just load the existing collection
            vector_db.create_index([], force_rebuild=False)

        # Initialize answer generator
        answer_gen = AnswerGenerator()

        # Initialize database
        init_db()

        print("🚀 Application ready!")
    except Exception as e:
        print(f"⚠️ Initialization failed: {str(e)}")
        raise

@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest, db: Session = Depends(get_db)):
    try:
        # Retrieve relevant context
        context_chunks = vector_db.search(request.question, k=request.max_context)

        # Generate answer
        answer = answer_gen.generate_answer(
            context="\n".join(context_chunks),
            question=request.question
        )

        # Get or create conversation
        if request.conversation_id:
            conversation = db.query(Conversation).filter(
                Conversation.id == request.conversation_id
            ).first()
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            # Create new conversation with first question as title
            conversation = Conversation(
                title=request.question[:100]  # Use first 100 chars of question as title
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # Save message
        message = Message(
            conversation_id=conversation.id,
            question=request.question,
            answer=answer,
            context_chunks=context_chunks
        )
        db.add(message)
        db.commit()
        db.refresh(message)

        return {
            "question": request.question,
            "answer": answer,
            "context_chunks": context_chunks,
            "conversation_id": conversation.id,
            "message_id": message.id
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )

@app.get("/conversations", response_model=list[ConversationResponse])
async def get_conversations(db: Session = Depends(get_db), limit: int = 20):
    """Get recent conversations"""
    conversations = db.query(Conversation).order_by(
        Conversation.updated_at.desc()
    ).limit(limit).all()
    return conversations

@app.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Get a specific conversation with all messages"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Delete a conversation and all its messages"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.delete(conversation)
    db.commit()
    return {"message": "Conversation deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)