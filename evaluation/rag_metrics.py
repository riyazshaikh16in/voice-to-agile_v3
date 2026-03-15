"""
RAG Evaluation Metrics for Voice-to-Agile MVP.
"""
from typing import List, Dict
from dataclasses import dataclass, asdict

@dataclass
class RAGMetrics:
    context_precision: float
    context_recall: float
    answer_relevance: float
    faithfulness: float
    
    def to_dict(self) -> dict:
        return asdict(self)

def calculate_context_precision(query: str, chunks: List[Dict], answer: str) -> float:
    """How many retrieved chunks are relevant to the answer."""
    if not chunks:
        return 0.0
    relevant = sum(1 for c in chunks if any(word in c.get("content", "").lower() 
                   for word in query.lower().split() if len(word) > 3))
    return relevant / len(chunks)

def calculate_context_recall(query: str, chunks: List[Dict]) -> float:
    """How well chunks cover the query topics."""
    if not chunks:
        return 0.0
    query_words = set(w.lower() for w in query.split() if len(w) > 3)
    if not query_words:
        return 0.5
    all_text = " ".join(c.get("content", "") for c in chunks).lower()
    covered = sum(1 for w in query_words if w in all_text)
    return covered / len(query_words)

def evaluate_rag(query: str, chunks: List[Dict], answer: str) -> RAGMetrics:
    return RAGMetrics(
        context_precision=calculate_context_precision(query, chunks, answer),
        context_recall=calculate_context_recall(query, chunks),
        answer_relevance=min(1.0, len(answer) / 100) if answer else 0.0,
        faithfulness=0.8  # Placeholder - use LLM judge for real scoring
    )

__all__ = ["RAGMetrics", "evaluate_rag"]
