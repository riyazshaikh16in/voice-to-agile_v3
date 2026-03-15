"""
Document Chunker for Voice-to-Agile MVP.
Splits documents into chunks for RAG embedding.
"""
from typing import List
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP, KNOWLEDGE_BASE_PATH


class ChunkingError(Exception):
    pass


def load_document(file_path: str) -> str:
    """Load text content from a file."""
    path = Path(file_path)
    if not path.exists():
        raise ChunkingError(f"File not found: {file_path}")
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, source: str = "unknown",
               chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP) -> List[Document]:
    """Split text into chunks."""
    if not text.strip():
        return []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len
    )
    chunks = splitter.split_text(text)
    return [
        Document(
            page_content=chunk,
            metadata={"source": source, "chunk_index": i, "total_chunks": len(chunks), "chunk_size": len(chunk)}
        ) for i, chunk in enumerate(chunks)
    ]


def chunk_document(file_path: str) -> List[Document]:
    """Load and chunk a single document."""
    text = load_document(file_path)
    source = Path(file_path).name
    return chunk_text(text, source)


def chunk_directory(directory: str = KNOWLEDGE_BASE_PATH,
                    extensions: List[str] = None) -> List[Document]:
    """Load and chunk all documents in a directory."""
    if extensions is None:
        extensions = ['.md', '.txt']
    all_chunks = []
    dir_path = Path(directory)
    if not dir_path.exists():
        raise ChunkingError(f"Directory not found: {directory}")
    for file_path in sorted(dir_path.iterdir()):
        if file_path.suffix.lower() in extensions:
            try:
                chunks = chunk_document(str(file_path))
                all_chunks.extend(chunks)
            except Exception as e:
                print(f"  Warning: Failed to chunk {file_path.name}: {e}")
    return all_chunks


def get_chunk_stats(chunks: List[Document]) -> dict:
    """Get statistics about chunks."""
    if not chunks:
        return {"total_chunks": 0}
    sizes = [len(c.page_content) for c in chunks]
    sources = set(c.metadata.get("source", "unknown") for c in chunks)
    return {
        "total_chunks": len(chunks), "total_characters": sum(sizes),
        "avg_chunk_size": sum(sizes) / len(sizes),
        "min_chunk_size": min(sizes), "max_chunk_size": max(sizes),
        "unique_sources": len(sources), "sources": list(sources)
    }


__all__ = ["load_document", "chunk_text", "chunk_document", "chunk_directory", "get_chunk_stats", "ChunkingError"]
