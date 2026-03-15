"""
Document Retriever for Voice-to-Agile MVP.
Wrapper around RAGStore for Agent 2 usage.
"""
from typing import List
from models.schemas import RetrievedChunk
from rag.embeddings import RAGStore
from config.settings import TOP_K_RESULTS


_store_instance = None


def get_store() -> RAGStore:
    global _store_instance
    if _store_instance is None:
        _store_instance = RAGStore()
    return _store_instance


def retrieve_chunks(query: str, n_results: int = TOP_K_RESULTS) -> List[RetrievedChunk]:
    """Retrieve chunks as RetrievedChunk objects."""
    store = get_store()
    results = store.retrieve(query, top_k=n_results)
    return [
        RetrievedChunk(
            content=r["content"], source=r["source"],
            relevance_score=r["relevance_score"], chunk_index=r.get("chunk_index", 0)
        ) for r in results
    ]


__all__ = ["retrieve_chunks", "get_store"]
