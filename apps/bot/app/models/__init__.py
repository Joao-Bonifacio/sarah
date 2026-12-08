# apps/ai-engine/app/models/__init__.py
from pydantic import BaseModel, Field
from typing import Optional

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    models: dict[str, str]

class TranscriptionRequest(BaseModel):
    """STT transcription request."""
    audio: str  # base64 encoded
    language: Optional[str] = None

class TranscriptionResult(BaseModel):
    """STT transcription result."""
    text: str
    language: str
    confidence: Optional[float] = None

class ChatMessage(BaseModel):
    """Chat message."""
    role: str  # "user" | "assistant"
    content: str

class ChatRequest(BaseModel):
    """LLM chat request."""
    message: str = Field(min_length=1)
    history: list[ChatMessage] = Field(default_factory=list)

class ChatResponse(BaseModel):
    """LLM chat response."""
    response: str

class SynthesizeRequest(BaseModel):
    """TTS synthesis request."""
    text: str = Field(min_length=1)
    language: str = "en"

class SynthesizeResult(BaseModel):
    """TTS synthesis result."""
    audio_url: str  # base64 data URL
