# GitaGPT - Bhagavad Gita Chatbot

An intelligent chatbot powered by RAG (Retrieval-Augmented Generation) that answers questions about the Bhagavad Gita using OpenAI GPT-3.5 and ChromaDB vector database.

![GitaGPT](https://img.shields.io/badge/Python-3.11-blue)
![Next.js](https://img.shields.io/badge/Next.js-16.0-black)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## Features

- **Beautiful Book Opening Animation** - 3D animated book flip with Framer Motion
- **Intelligent Q&A** - RAG-based system using ChromaDB and OpenAI GPT-3.5
- **Conversation History** - Persistent storage of all conversations and messages
- **Modern UI** - Built with Next.js 16, React 19, and Tailwind CSS 4
- **Vector Search** - Semantic search using sentence transformers
- **Docker Support** - Easy deployment with Docker Compose
- **Responsive Design** - Works on desktop, tablet, and mobile devices

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **ChromaDB** - Vector database for embeddings (1,942+ embeddings)
- **OpenAI GPT-3.5** - Answer generation
- **SQLite** - Conversation and message persistence
- **Sentence Transformers** - Text embeddings (all-MiniLM-L6-v2)

### Frontend
- **Next.js 16** - React framework with App Router
- **React 19** - UI library
- **Tailwind CSS 4** - Styling
- **Framer Motion** - Animations
- **TypeScript** - Type safety
- **Lucide React** - Icons

## Quick Start

> **Important**: Before running the application for the first time, you need to download the Bhagavad Gita PDF. See [backend/data/README.md](backend/data/README.md) for download instructions and sources. The PDF is required to build the initial vector database index.

### Option 1: Docker (Recommended)

See [DOCKER_README.md](DOCKER_README.md) for detailed Docker instructions.

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Add your OpenAI API key to .env
# OPENAI_API_KEY=your_key_here

# 3. Start services
docker-compose up --build

# 4. Access the app at http://localhost:3000
```

### Option 2: Local Development

#### Prerequisites
- Python 3.11+
- Node.js 20+
- OpenAI API key

#### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv gita_env
source gita_env/bin/activate  # On Windows: gita_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run backend
python app/main.py
# Backend will be available at http://localhost:8000
```

#### Frontend Setup

```bash
# Navigate to frontend (in a new terminal)
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
# Frontend will be available at http://localhost:3000
```

## Project Structure

```
GitaGPT/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── database.py          # Database setup
│   │   ├── models.py            # SQLAlchemy models
│   │   └── schemas.py           # Pydantic schemas
│   ├── utils/
│   │   ├── loader.py            # PDF text extraction
│   │   └── rag.py               # RAG implementation
│   ├── data/
│   │   ├── bhagavad_gita.pdf    # Source text
│   │   └── chat_history.db      # SQLite database
│   ├── chroma_db/               # Vector database
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx         # Main page
│   │   │   ├── layout.tsx       # Root layout
│   │   │   └── globals.css      # Global styles
│   │   └── components/
│   │       ├── BookAnimation.tsx    # 3D book animation
│   │       └── ChatInterface.tsx    # Chat UI
│   ├── public/
│   ├── package.json
│   ├── next.config.ts
│   ├── tailwind.config.ts
│   ├── Dockerfile
│   └── .dockerignore
├── docker-compose.yml
├── .env.example
├── README.md
└── DOCKER_README.md
```

## API Documentation

### Endpoints

#### `POST /ask`
Ask a question to the chatbot.

**Request:**
```json
{
  "question": "What is dharma?",
  "conversation_id": 1,  // optional
  "max_context": 3       // optional, default: 3
}
```

**Response:**
```json
{
  "question": "What is dharma?",
  "answer": "Dharma is a fundamental concept...",
  "context_chunks": ["chunk1", "chunk2", "chunk3"],
  "conversation_id": 1,
  "message_id": 7
}
```

#### `GET /conversations`
Get recent conversations (limit: 20).

#### `GET /conversations/{id}`
Get a specific conversation with all messages.

#### `DELETE /conversations/{id}`
Delete a conversation and all its messages.

#### `GET /health`
Health check endpoint for Docker.

### Interactive API Docs

When the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment Variables

### Backend (.env)
```bash
OPENAI_API_KEY=your_openai_api_key_here
LLM_PROVIDER=openai
DATABASE_PATH=data/chat_history.db
CHROMA_PERSIST_DIR=chroma_db
FORCE_REBUILD_INDEX=false
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development

### Running Tests

```bash
cd backend
python test_query.py
```

### Rebuilding Vector Index

To rebuild the ChromaDB index from the PDF:

```bash
cd backend
export FORCE_REBUILD_INDEX=true
python app/main.py
```

### Building for Production

**Frontend:**
```bash
cd frontend
npm run build
npm start
```

**Backend:**
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Features in Detail

### RAG Implementation
- Extracts text from Bhagavad Gita PDF using PyMuPDF
- Chunks text into 500-character segments with 50-character overlap
- Generates embeddings using Sentence Transformers (all-MiniLM-L6-v2)
- Stores embeddings in ChromaDB for fast similarity search
- Retrieves top-k relevant chunks for each question
- Generates contextual answers using OpenAI GPT-3.5

### Conversation Persistence
- SQLite database stores all conversations and messages
- Each conversation has a unique ID and title
- Messages include question, answer, and context chunks
- Timestamps track creation and updates

### UI/UX
- Beautiful book opening animation on first load
- Smooth transitions between screens
- Loading indicators during API calls
- Error handling with user-friendly messages
- Suggested questions for new users
- Mobile-responsive design

## Troubleshooting

### Backend Issues

**ChromaDB not loading:**
- Check if `chroma_db` directory exists
- Set `FORCE_REBUILD_INDEX=true` to rebuild

**OpenAI API errors:**
- Verify your API key in .env
- Check API key has sufficient credits
- Ensure `LLM_PROVIDER=openai` is set correctly

### Frontend Issues

**Cannot connect to backend:**
- Verify backend is running on port 8000
- Check CORS is enabled in backend
- Verify `NEXT_PUBLIC_API_URL` is correct

**Build errors:**
- Delete `.next` folder and rebuild
- Clear npm cache: `npm cache clean --force`
- Reinstall dependencies: `rm -rf node_modules && npm install`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- **Bhagavad Gita translation** - Source text used for the knowledge base
- **OpenAI** - GPT-3.5 model for answer generation
- **ChromaDB** - Vector database
- **Sentence Transformers** - Text embeddings

## Contact

For questions or feedback, please open an issue on GitHub.

---

Built with dedication to making ancient wisdom accessible through modern technology. 🕉️

## Forge acceptance test

This section is a test of the Forge PR tools. It is harmless and will be closed unmerged.
Second line, added on the stacked branch B.
