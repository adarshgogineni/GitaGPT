# Docker Deployment Guide

This guide explains how to run GitaGPT using Docker Compose.

## Prerequisites

- Docker installed ([Get Docker](https://docs.docker.com/get-docker/))
- Docker Compose installed (included with Docker Desktop)
- OpenAI API key

## Quick Start

1. **Set up environment variables:**

   Copy the `.env.example` file to `.env` in the project root:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   LLM_PROVIDER=openai
   ```

2. **Build and start the services:**

   ```bash
   docker-compose up --build
   ```

   This will:
   - Build the backend and frontend Docker images
   - Start both services
   - Backend will be available at http://localhost:8000
   - Frontend will be available at http://localhost:3000

3. **Access the application:**

   Open your browser and navigate to:
   ```
   http://localhost:3000
   ```

## Docker Compose Services

### Backend Service
- **Port:** 8000
- **Container:** gitagpt-backend
- **Volumes:**
  - `./backend/data` - SQLite database storage
  - `./backend/chroma_db` - Vector database persistence
  - `./backend/bhagavad_gita_text` - Source text files

### Frontend Service
- **Port:** 3000
- **Container:** gitagpt-frontend
- **Depends on:** backend service

## Useful Commands

**Start services in detached mode:**
```bash
docker-compose up -d
```

**Stop services:**
```bash
docker-compose down
```

**View logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Rebuild services after code changes:**
```bash
docker-compose up --build
```

**Remove volumes (reset database and vector store):**
```bash
docker-compose down -v
```

## Development vs Production

The current Docker setup is optimized for development. For production deployment:

1. Use production-grade WSGI server (e.g., Gunicorn for backend)
2. Configure proper CORS origins instead of allowing all (*)
3. Use environment-specific .env files
4. Set up proper secrets management
5. Add health monitoring and logging
6. Configure resource limits

## Troubleshooting

**Port already in use:**
If ports 3000 or 8000 are already in use, you can change them in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Change host port (left side)
```

**Rebuilding vector index:**
If you need to rebuild the ChromaDB index from scratch:
```bash
docker-compose exec backend rm -rf /app/chroma_db/*
docker-compose restart backend
```

**Checking service health:**
```bash
# Backend health
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000
```
