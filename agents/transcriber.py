"""
Voice Transcription using OpenAI Whisper API.
"""
import os
import tempfile
from typing import Optional
from openai import OpenAI
from config.settings import OPENAI_API_KEY


def transcribe_audio(file_path: str) -> str:
    """Transcribe audio file using Whisper API."""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not configured")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    client = OpenAI(api_key=OPENAI_API_KEY)
    with open(file_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text"
        )
    return transcript.strip()


def transcribe_bytes(audio_bytes: bytes, filename: str = "audio.wav") -> str:
    """Transcribe audio from bytes (for Streamlit file uploads)."""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not configured")

    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(filename)[1], delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        return transcribe_audio(tmp_path)
    finally:
        os.unlink(tmp_path)


__all__ = ["transcribe_audio", "transcribe_bytes"]
