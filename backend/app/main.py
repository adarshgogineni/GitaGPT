from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from datetime import datetime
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
from app.config import get_settings
from app.logging_config import configure_logging
from app.middleware.error_handler import global_exception_handler
import logging

# Load settings
settings = get_settings()

# Configure logging
configure_logging(settings.environment)
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Bhagavad Gita Chatbot API",
    description="RAG-based Q&A System for Bhagavad Gita",
    version="0.1.0"
)

# Add rate limiter to app state
app.state.limiter = limiter

# Add exception handlers
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Rate limit exceeded. Please try again in a few moments.",
            "retry_after": "60 seconds"
        }
    )

# Add global exception handler (catches all unhandled exceptions)
app.add_exception_handler(Exception, global_exception_handler)

# Enable CORS with configured origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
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
    """
    Basic liveness check - is the service running?
    Used by Railway and other platforms to verify the service is alive.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "GitaGPT API",
        "version": app.version
    }


@app.get("/health/ready")
async def readiness_check():
    """
    Readiness check - is the service ready to handle requests?
    Verifies that all critical dependencies are initialized.
    """
    try:
        # Check if vector DB is initialized
        if not hasattr(app, '__dict__') or 'vector_db' not in globals():
            return JSONResponse(
                status_code=503,
                content={
                    "status": "not_ready",
                    "reason": "Vector DB not initialized",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )

        vector_db_status = "ok" if vector_db and vector_db.collection else "not_initialized"

        # Check if answer generator is initialized
        answer_gen_status = "ok" if answer_gen else "not_initialized"

        # Check if API key is configured
        api_key_status = "ok" if settings.openai_api_key else "missing"

        # Service is ready only if all components are initialized
        all_ready = (
            vector_db_status == "ok" and
            answer_gen_status == "ok" and
            api_key_status == "ok"
        )

        status_code = 200 if all_ready else 503

        return JSONResponse(
            status_code=status_code,
            content={
                "status": "ready" if all_ready else "not_ready",
                "timestamp": datetime.utcnow().isoformat(),
                "components": {
                    "vector_db": vector_db_status,
                    "llm": answer_gen_status,
                    "api_key": api_key_status
                }
            }
        )
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "reason": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )

# Rest of your existing code below...
# Load and prepare data once at startup
@app.on_event("startup")
async def startup_event():
    global vector_db, answer_gen
    try:
        logger.info(f"🚀 Starting GitaGPT API (Environment: {settings.environment})")
        logger.info(f"LLM Provider: {settings.llm_provider}")
        backend_dir = Path(__file__).parent.parent

        # Initialize ChromaDB
        chroma_dir = backend_dir / settings.chroma_persist_dir
        vector_db = VectorDB(persist_directory=str(chroma_dir))

        # Check if we need to rebuild the index
        if settings.force_rebuild_index or not vector_db.collection_exists():
            print("🔄 Building vector index from PDF...")

            # 1. Load PDF
            pdf_path = backend_dir / "data" / "bhagavad_gita.pdf"
            text = load_pdf_text(pdf_path)

            # 2. Chunk text
            chunks = chunk_text(text)

            # 3. Create index
            vector_db.create_index(chunks, force_rebuild=settings.force_rebuild_index)
        else:
            print("📚 Loading existing vector index...")
            # Just load the existing collection
            vector_db.create_index([], force_rebuild=False)

        # Initialize answer generator with API key from settings
        answer_gen = AnswerGenerator(
            api_key=settings.openai_api_key,
            provider=settings.llm_provider
        )

        # Initialize database
        init_db()

        logger.info("✅ Application ready!")
    except Exception as e:
        logger.error(f"⚠️ Initialization failed: {str(e)}", exc_info=True)
        raise

@app.post("/ask", response_model=QuestionResponse)
@limiter.limit("10/minute")
async def ask_question(request: Request, question_data: QuestionRequest, db: Session = Depends(get_db)):
    try:
        # Retrieve relevant context
        context_chunks = vector_db.search(question_data.question, k=question_data.max_context)

        # Generate answer
        answer = answer_gen.generate_answer(
            context="\n".join(context_chunks),
            question=question_data.question
        )

        # Get or create conversation
        if question_data.conversation_id:
            conversation = db.query(Conversation).filter(
                Conversation.id == question_data.conversation_id
            ).first()
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            # Create new conversation with first question as title
            conversation = Conversation(
                title=question_data.question[:100]  # Use first 100 chars of question as title
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # Save message
        message = Message(
            conversation_id=conversation.id,
            question=question_data.question,
            answer=answer,
            context_chunks=context_chunks
        )
        db.add(message)
        db.commit()
        db.refresh(message)

        # Format sources for frontend
        sources = [
            {
                "text": chunk,
                "metadata": {
                    "chapter": None,  # Could extract from text if needed
                    "verse": None
                }
            }
            for chunk in context_chunks
        ]

        return {
            "question": question_data.question,
            "answer": answer,
            "context_chunks": context_chunks,  # Keep for backwards compatibility
            "sources": sources,  # New formatted sources for frontend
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