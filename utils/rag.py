import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables

class VectorDB:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.chunks = []
        
        
    def create_index(self, chunks: List[str]):
        """Create FAISS index from text chunks"""
        self.chunks = chunks
        embeddings = self.model.encode(chunks, show_progress_bar=True)
        dimension = embeddings.shape[1]
        
        # Create FAISS index
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(np.array(embeddings).astype('float32'))
        print(f"✅ Created index with {self.index.ntotal} vectors")
        
    def search(self, query: str, k: int = 3) -> List[str]:
        """Semantic search for relevant chunks"""
        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(query_embedding, k)
        return [self.chunks[i] for i in indices[0]]

class AnswerGenerator:
    def __init__(self):
        self.llm_provider = os.getenv("LLM_PROVIDER", "openai")
        
    def generate_answer(self, context: str, question: str) -> str:
        """Generate answer using specified LLM"""
        if self.llm_provider == "openai":
            return self._openai_answer(context, question)
        else:
            return self._local_llm_answer(context, question)
            
    def _openai_answer(self, context: str, question: str) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a Bhagavad Gita expert. Use this context:\n{context}"},
                {"role": "user", "content": question}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content
    
    def _local_llm_answer(self, context: str, question: str) -> str:
        # Example for HuggingFace (requires transformers)
        from transformers import pipeline
        generator = pipeline('text-generation', model='gpt2')
        return generator(
            f"Context: {context}\nQuestion: {question}\nAnswer:",
            max_length=200
        )[0]['generated_text']