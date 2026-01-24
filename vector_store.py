"""
FAISS Vector Store Manager
Handles embedding and retrieval for the RAG system
"""

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
from config import Config
import pickle
import os


class VectorStoreManager:
    """
    Manages FAISS vector database for dynamic RAG.
    Each research session creates a new index.
    """
    
    def __init__(self):
        # Load embedding model
        print(f"Loading embedding model: {Config.EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(Config.EMBEDDING_MODEL)
        
        # Initialize FAISS index
        self.index = None
        self.documents = []
        self.metadata = []
        
    def create_index(self, documents: List[Dict]) -> bool:
        """
        Create a new FAISS index from documents
        
        Args:
            documents: List of document dicts with 'text' and 'metadata'
            
        Returns:
            Success boolean
        """
        try:
            if not documents:
                print(" No documents to index")
                return False
            
            # Extract texts
            texts = [doc["text"] for doc in documents]
            
            print(f" Embedding {len(texts)} document chunks...")
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(
                texts,
                show_progress_bar=True,
                convert_to_numpy=True
            )
            
            # Create FAISS index
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)  # L2 distance
            
            # Add embeddings to index
            self.index.add(embeddings.astype('float32'))
            
            # Store documents and metadata
            self.documents = documents
            self.metadata = [doc.get("metadata", {}) for doc in documents]
        
            print(f" Index created with {self.index.ntotal} vectors")
            return True
            
        except Exception as e:
            print(f"Failed to create index: {str(e)}")
            return False
    
    def search(
        self, 
        query: str, 
        k: int = 5, 
        score_threshold: Optional[float] = None
    ) -> List[Dict]:
        """
        Search the vector store for relevant documents
        
        Args:
            query: Search query
            k: Number of results to return
            score_threshold: Optional minimum similarity score
            
        Returns:
            List of matching documents with scores
        """
        if self.index is None or self.index.ntotal == 0:
            print("Index is empty or not created")
            return []
        
        try:
            # Embed query
            query_embedding = self.embedding_model.encode([query])
            
            # Search FAISS
            distances, indices = self.index.search(
                query_embedding.astype('float32'), 
                k
            )
            
            # Compile results
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx < len(self.documents):
                    # Convert L2 distance to similarity score (inverse)
                    similarity = 1 / (1 + distance)
                    
                    if score_threshold is None or similarity >= score_threshold:
                        results.append({
                            "text": self.documents[idx]["text"],
                            "metadata": self.metadata[idx],
                            "score": float(similarity),
                            "rank": i + 1
                        })
            
            return results
            
        except Exception as e:
            print(f"Search failed: {str(e)}")
            return []
    
    def get_relevant_context(self, query: str, max_chars: int = 3000) -> str:
        """
        Get relevant context as a single string for LLM prompts
        
        Args:
            query: Search query
            max_chars: Maximum characters to return
            
        Returns:
            Concatenated context string
        """
        results = self.search(query, k=10)
        
        context_parts = []
        total_chars = 0
        
        for result in results:
            text = result["text"]
            source = result["metadata"].get("source", "Unknown")
            
            # Format with source
            chunk = f"[Source: {source}]\n{text}\n\n"
            
            if total_chars + len(chunk) > max_chars:
                break
            
            context_parts.append(chunk)
            total_chars += len(chunk)
        
        return "".join(context_parts)
    
    def save_index(self, session_id: str) -> bool:
        """
        Save the current index to disk
        
        Args:
            session_id: Unique identifier for this research session
            
        Returns:
            Success boolean
        """
        try:
            if self.index is None:
                return False
            
            # Create session directory
            session_dir = Config.FAISS_INDEX_DIR / session_id
            session_dir.mkdir(exist_ok=True)
            
            # Save FAISS index
            index_path = session_dir / "index.faiss"
            faiss.write_index(self.index, str(index_path))
            
            # Save documents and metadata
            data_path = session_dir / "data.pkl"
            with open(data_path, 'wb') as f:
                pickle.dump({
                    "documents": self.documents,
                    "metadata": self.metadata
                }, f)
            
            print(f" Index saved to {session_dir}")
            return True
            
        except Exception as e:
            print(f"Failed to save index: {str(e)}")
            return False
    
    def load_index(self, session_id: str) -> bool:
        """
        Load a saved index from disk
        
        Args:
            session_id: Session identifier
            
        Returns:
            Success boolean
        """
        try:
            session_dir = Config.FAISS_INDEX_DIR / session_id
            
            if not session_dir.exists():
                print(f"Session {session_id} not found")
                return False
            
            # Load FAISS index
            index_path = session_dir / "index.faiss"
            self.index = faiss.read_index(str(index_path))
            
            # Load documents and metadata
            data_path = session_dir / "data.pkl"
            with open(data_path, 'rb') as f:
                data = pickle.load(f)
                self.documents = data["documents"]
                self.metadata = data["metadata"]
            
            print(f"Index loaded from {session_dir}")
            return True
            
        except Exception as e:
            print(f"Failed to load index: {str(e)}")
            return False
    
    def get_statistics(self) -> Dict:
        """Get statistics about the current index"""
        return {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": Config.VECTOR_DIMENSION,
            "embedding_model": Config.EMBEDDING_MODEL,
            "total_documents": len(self.documents)
        }
    
    def clear_index(self):
        """Clear the current index and documents"""
        self.index = None
        self.documents = []
        self.metadata = []
        print(" Index cleared")
