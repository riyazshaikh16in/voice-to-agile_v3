"""
Vector Embeddings Store using ChromaDB.
Manages vector database for RAG retrieval.
"""
import os
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from config.settings import CHROMA_PATH, TOP_K_RESULTS, KNOWLEDGE_BASE_PATH
from rag.chunker import chunk_directory, get_chunk_stats


class RAGStoreError(Exception):
    pass


class RAGStore:
    """
    Vector store for RAG retrieval using ChromaDB.
    Uses SentenceTransformers for local embeddings (no API key needed).
    """

    def __init__(self, persist_dir: str = CHROMA_PATH, collection_name: str = "voice_to_agile"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        os.makedirs(persist_dir, exist_ok=True)

        # Use SentenceTransformer for local embeddings
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer('all-MiniLM-L6-v2')
        except ImportError:
            self._model = None

        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Voice-to-Agile RAG knowledge base"}
        )

    def _embed(self, text: str) -> List[float]:
        """Generate embedding for text."""
        if self._model:
            return self._model.encode(text).tolist()
        # Fallback: use chromadb's default embedding
        raise RAGStoreError("SentenceTransformer not available")

    def ingest(self, knowledge_base_dir: str = KNOWLEDGE_BASE_PATH, clear_existing: bool = False) -> Dict:
        """Ingest documents from knowledge base directory."""
        if clear_existing:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.get_or_create_collection(name=self.collection_name)

        chunks = chunk_directory(knowledge_base_dir)
        if not chunks:
            return {"status": "no_documents", "chunks_added": 0}

        stats = get_chunk_stats(chunks)
        
        for i, chunk in enumerate(chunks):
            try:
                embedding = self._embed(chunk.page_content)
                self.collection.add(
                    ids=[f"chunk_{i}"],
                    embeddings=[embedding],
                    documents=[chunk.page_content],
                    metadatas=[chunk.metadata]
                )
            except Exception as e:
                print(f"  Warning: Failed to embed chunk {i}: {e}")

        stats["status"] = "success"
        stats["chunks_added"] = len(chunks)
        return stats

    def retrieve(self, query: str, top_k: int = TOP_K_RESULTS) -> List[Dict]:
        """Retrieve relevant chunks for a query."""
        if self.collection.count() == 0:
            return []

        try:
            query_embedding = self._embed(query)
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count())
            )
        except Exception:
            # Fallback: use text query
            results = self.collection.query(
                query_texts=[query],
                n_results=min(top_k, self.collection.count())
            )

        formatted = []
        for i in range(len(results["documents"][0])):
            doc = results["documents"][0][i]
            meta = results["metadatas"][0][i]
            distance = results["distances"][0][i]
            similarity = 1 / (1 + distance)
            formatted.append({
                "content": doc,
                "source": meta.get("source", "unknown"),
                "chunk_index": meta.get("chunk_index", 0),
                "relevance_score": round(similarity, 4)
            })
        return formatted

    def retrieve_multi(self, queries: List[str], top_k_per_query: int = 3) -> List[Dict]:
        """Retrieve for multiple queries, deduplicate results."""
        seen = set()
        all_results = []
        for query in queries:
            results = self.retrieve(query, top_k=top_k_per_query)
            for r in results:
                key = r["content"][:100]
                if key not in seen:
                    seen.add(key)
                    all_results.append(r)
        all_results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return all_results

    def get_stats(self) -> Dict:
        """Get store statistics."""
        return {
            "total_documents": self.collection.count(),
            "collection_name": self.collection_name,
            "persist_dir": self.persist_dir,
        }


__all__ = ["RAGStore", "RAGStoreError"]
