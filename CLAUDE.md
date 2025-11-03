# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

### Before starting work
- Always in plan mode to make a plan
- After get the plan, make sure you Write the plan to .claude/tasks/TASK_NAME.md.
- The plan should be a detailed implementation plan and the reasoning behind them, as well as tasks broken down.
- If the task require external knowledge or certain package, also research to get latest knowledge (Use Task tool for research)
- Don't over plan it, always think MVP.
- Once you write the plan, firstly ask me to review it. Do not continue until I approve the plan.

### While implementing
- You should update the plan as you work.
- After you complete tasks in the plan, you should update and append detailed descriptions of the changes you made, so following tasks can be easily hand over to other engineers.


## Project Overview

GitaGPT is a RAG (Retrieval Augmented Generation) based chatbot API for querying the Bhagavad Gita. It uses semantic search to find relevant passages from the Bhagavad Gita PDF and generates contextual answers using LLMs.

**Tech Stack:**
- FastAPI for the REST API
- FAISS for vector similarity search
- Sentence Transformers (`all-MiniLM-L6-v2`) for embeddings
- OpenAI GPT-3.5-turbo for answer generation (configurable via env)
- PyPDF2 for PDF text extraction
- LangChain for text chunking

## Environment Setup

The project uses a Python virtual environment located at `gita_env/`:

```bash
# Activate virtual environment
source gita_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Required Environment Variables** (create `.env` file):
- `OPENAI_API_KEY` - Required for OpenAI-based answer generation
- `LLM_PROVIDER` - Optional, defaults to "openai" (alternative: use local LLM)

## Running the Application

```bash
# Start the FastAPI server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- Main endpoint: `http://localhost:8000`
- Health check: `GET /`
- Q&A endpoint: `POST /ask`

## Architecture

### Data Pipeline Flow

1. **Startup Initialization** (main.py:34-52):
   - Load PDF from `data/bhagavad_gita.pdf`
   - Extract and clean text using PyPDF2
   - Chunk text into 500-character segments with 50-char overlap
   - Generate embeddings using SentenceTransformer
   - Build FAISS index for semantic search

2. **Query Processing** (main.py:63-85):
   - Encode user question into embedding vector
   - Search FAISS index for top-k similar chunks (default k=3)
   - Pass retrieved context + question to LLM
   - Return generated answer with source chunks

### Module Structure

**`utils/loader.py`**: Text extraction and preprocessing
- `load_pdf_text()`: Extracts text from PDF with progress tracking
- `clean_text()`: Normalizes whitespace and removes non-ASCII characters
- `chunk_text()`: Uses RecursiveCharacterTextSplitter for semantic chunking

**`utils/rag.py`**: Core RAG implementation
- `VectorDB`: Manages FAISS index and semantic search
  - Embeddings: `all-MiniLM-L6-v2` (384-dimensional vectors)
  - Index type: FAISS IndexFlatL2 (L2 distance)
- `AnswerGenerator`: LLM answer generation with provider abstraction
  - OpenAI mode: Uses GPT-3.5-turbo with temperature=0.3
  - Local mode: Fallback to HuggingFace transformers (requires additional setup)

**`main.py`**: FastAPI application
- Global state: `vector_db` and `answer_gen` initialized at startup
- CORS enabled for all origins (suitable for development)

## API Usage

**POST /ask**
```json
{
  "question": "What does Krishna say about dharma?",
  "max_context": 3  // Optional: number of context chunks
}
```

Response includes answer, original question, and retrieved context chunks.

## Data Requirements

Place the Bhagavad Gita PDF at: `data/bhagavad_gita.pdf`

The system expects a PDF format that PyPDF2 can parse. Text extraction happens during startup and is kept in memory.

## Key Implementation Details

- **Vector Database**: FAISS index is created in-memory during startup. No persistence layer currently implemented - index is rebuilt on each restart.
- **Chunking Strategy**: 500 chars with 50-char overlap ensures verses aren't split awkwardly while maintaining context.
- **Model Choice**: `all-MiniLM-L6-v2` provides good balance of speed and accuracy for semantic search (384 dimensions, ~90MB model).
- **LLM Temperature**: Set to 0.3 for consistent, focused responses based on Gita teachings.
