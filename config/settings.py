"""
Configuration Settings for Voice-to-Agile MVP.
Unified secrets access and shared configuration.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============== PROJECT PATHS ==============
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = str(DATA_DIR / "voice_agile.db")
CHROMA_PATH = str(DATA_DIR / "chroma_db")
KNOWLEDGE_BASE_PATH = str(DATA_DIR / "knowledge_base")
PROMPTS_DIR = PROJECT_ROOT / "config" / "prompts"
CHECKPOINT_DB_PATH = str(DATA_DIR / "checkpoints.db")

# ============== API KEYS ==============
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")

# ============== LLM SETTINGS ==============
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4096"))

# ============== EMBEDDING SETTINGS ==============
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))

# ============== PIPELINE SETTINGS ==============
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
PIPELINE_TIMEOUT = int(os.getenv("PIPELINE_TIMEOUT", "300"))

# ============== COMPLIANCE FRAMEWORKS ==============
SUPPORTED_FRAMEWORKS = ["HIPAA", "SOC2", "GDPR", "ISO27001"]

# ============== VALIDATION ==============
def validate_config() -> dict:
    """Validate critical configuration."""
    issues = []
    if not OPENAI_API_KEY:
        issues.append("OPENAI_API_KEY not set")
    if not os.path.exists(KNOWLEDGE_BASE_PATH):
        issues.append(f"Knowledge base dir not found: {KNOWLEDGE_BASE_PATH}")
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "openai_configured": bool(OPENAI_API_KEY),
        "hf_configured": bool(HF_TOKEN),
        "knowledge_base_exists": os.path.exists(KNOWLEDGE_BASE_PATH),
        "database_dir_exists": os.path.exists(DATA_DIR),
    }

# Ensure data directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(KNOWLEDGE_BASE_PATH, exist_ok=True)
os.makedirs(os.path.dirname(CHECKPOINT_DB_PATH), exist_ok=True)

__all__ = [
    "PROJECT_ROOT", "DATA_DIR", "DATABASE_PATH", "CHROMA_PATH",
    "KNOWLEDGE_BASE_PATH", "PROMPTS_DIR", "CHECKPOINT_DB_PATH",
    "OPENAI_API_KEY", "HF_TOKEN",
    "LLM_MODEL", "LLM_TEMPERATURE", "LLM_MAX_TOKENS",
    "EMBEDDING_MODEL", "CHUNK_SIZE", "CHUNK_OVERLAP", "TOP_K_RESULTS",
    "MAX_RETRIES", "PIPELINE_TIMEOUT", "SUPPORTED_FRAMEWORKS",
    "validate_config",
]
