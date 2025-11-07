import chromadb
from sentence_transformers import SentenceTransformer
from typing import List
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root
project_root = Path(__file__).parent.parent.parent
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

class VectorDB:
    def __init__(self, persist_directory="./chroma_db"):
        """Initialize ChromaDB with persistence"""
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        # Get absolute path for persistence directory
        if not os.path.isabs(persist_directory):
            base_dir = Path(__file__).parent.parent
            persist_directory = str(base_dir / persist_directory)

        print(f"📂 ChromaDB persist directory: {persist_directory}")

        # Initialize ChromaDB PersistentClient (recommended for ChromaDB 1.x)
        self.client = chromadb.PersistentClient(path=persist_directory)

        self.collection_name = "bhagavad_gita"
        self.collection = None

    def collection_exists(self) -> bool:
        """Check if collection already exists"""
        try:
            existing_collections = self.client.list_collections()
            return any(col.name == self.collection_name for col in existing_collections)
        except Exception:
            return False

    def create_index(self, chunks: List[str], force_rebuild=False):
        """Create or load ChromaDB collection"""

        # Check if collection exists and load it
        if not force_rebuild and self.collection_exists():
            try:
                self.collection = self.client.get_collection(self.collection_name)
                count = self.collection.count()
                print(f"✅ Loaded existing index with {count} vectors")
                return
            except Exception as e:
                print(f"⚠️ Error loading collection: {e}")
                # Fall through to rebuild

        # Delete existing collection if force rebuild
        if self.collection_exists():
            print("🔄 Rebuilding index...")
            self.client.delete_collection(self.collection_name)

        # Create new collection
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "l2"}  # L2 distance like FAISS
        )

        if not chunks:
            print("⚠️ No chunks provided for indexing")
            return

        # Generate embeddings
        print(f"📊 Generating embeddings for {len(chunks)} chunks...")
        embeddings = self.model.encode(chunks, show_progress_bar=True)

        # Add to ChromaDB in batches (ChromaDB has batch size limits)
        batch_size = 5000
        for i in range(0, len(chunks), batch_size):
            batch_end = min(i + batch_size, len(chunks))
            batch_chunks = chunks[i:batch_end]
            batch_embeddings = embeddings[i:batch_end]
            batch_ids = [f"chunk_{j}" for j in range(i, batch_end)]

            self.collection.add(
                embeddings=batch_embeddings.tolist(),
                documents=batch_chunks,
                ids=batch_ids
            )
            print(f"  Added batch {i//batch_size + 1}: {len(batch_chunks)} chunks")

        print(f"✅ Created index with {len(chunks)} vectors")

    def search(self, query: str, k: int = 3) -> List[str]:
        """Semantic search for relevant chunks"""
        if not self.collection:
            # Try to load collection if not loaded
            if self.collection_exists():
                self.collection = self.client.get_collection(self.collection_name)
            else:
                raise Exception("No vector index available. Please create an index first.")

        # Encode query
        query_embedding = self.model.encode([query])

        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=k
        )

        # Return documents (ChromaDB returns nested lists)
        return results['documents'][0] if results['documents'] else []

class AnswerGenerator:
    def __init__(self, api_key: str = None, provider: str = None):
        # Use provided parameters or fall back to environment variables
        if provider is not None:
            self.llm_provider = provider.strip()
        else:
            provider_raw = os.getenv("LLM_PROVIDER", "openai")
            self.llm_provider = provider_raw.split('#')[0].strip().strip('"').strip("'")

        if api_key is not None:
            self.openai_key = api_key.strip()
        else:
            self.openai_key = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")

        # Debug output
        if self.llm_provider == "openai":
            if self.openai_key and self.openai_key != "your_openai_api_key_here":
                print(f"🔑 Using OpenAI API (key: ...{self.openai_key[-8:]})")
            else:
                print("⚠️  OpenAI API key not found, using local LLM fallback")

    def generate_answer(self, context: str, question: str) -> str:
        """Generate answer using specified LLM"""
        if self.llm_provider == "openai":
            if not self.openai_key or self.openai_key == "your_openai_api_key_here":
                # Fallback to context-only response
                return f"**Context from Bhagavad Gita:**\n\n{context}\n\n" \
                       f"*Note: OpenAI API key not configured. Please set OPENAI_API_KEY in .env file to get AI-generated answers.*"
            return self._openai_answer(context, question)
        else:
            return self._local_llm_answer(context, question)

    def _openai_answer(self, context: str, question: str) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"You are a Bhagavad Gita expert. Use this context:\n{context}"},
                    {"role": "user", "content": question}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"**Context from Bhagavad Gita:**\n\n{context}\n\n*Error generating answer: {str(e)}*"

    def _local_llm_answer(self, context: str, question: str) -> str:
        try:
            from transformers import pipeline
            generator = pipeline('text-generation', model='gpt2')
            prompt = f"Context: {context[:500]}\nQuestion: {question}\nAnswer:"
            result = generator(
                prompt,
                max_new_tokens=150,
                do_sample=True,
                temperature=0.7,
                pad_token_id=50256
            )
            return result[0]['generated_text']
        except Exception as e:
            # Fallback to context if local LLM fails
            return f"**Context from Bhagavad Gita:**\n\n{context}\n\n*Local LLM error: {str(e)}*"