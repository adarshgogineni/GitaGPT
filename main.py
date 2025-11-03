from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from utils.loader import load_pdf_text, chunk_text
from utils.rag import VectorDB, AnswerGenerator
import os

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
async def health_check():
    return {
        "status": "active",
        "service": "Bhagavad Gita Chatbot",
        "version": app.version
    }

# Rest of your existing code below...
# Load and prepare data once at startup
@app.on_event("startup")
async def startup_event():
    global vector_db, answer_gen
    try:
        # 1. Load PDF
        pdf_path = os.path.join("data", "bhagavad_gita.pdf")
        text = load_pdf_text(pdf_path)
        
        # 2. Chunk text
        chunks = chunk_text(text)
        
        # 3. Initialize components
        vector_db = VectorDB()
        vector_db.create_index(chunks)
        answer_gen = AnswerGenerator()
        
        print("🚀 Application ready!")
    except Exception as e:
        print(f"⚠️ Initialization failed: {str(e)}")
        raise

class QuestionRequest(BaseModel):
    question: str
    max_context: int = 3  # Number of chunks to use

class QuestionResponse(BaseModel):
    question: str
    answer: str
    context_chunks: list[str]

@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    try:
        # Retrieve relevant context
        context_chunks = vector_db.search(request.question, k=request.max_context)
        
        # Generate answer
        answer = answer_gen.generate_answer(
            context="\n".join(context_chunks),
            question=request.question
        )
        
        return {
            "question": request.question,
            "answer": answer,
            "context_chunks": context_chunks
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)