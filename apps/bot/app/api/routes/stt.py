"""Speech-to-Text API routes."""
import logging

from fastapi import APIRouter, HTTPException

from ...models import TranscriptionRequest, TranscriptionResult
from ...services.stt_service import get_stt_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/transcribe", tags=["stt"])


@router.post("", response_model=TranscriptionResult)
async def transcribe_audio(request: TranscriptionRequest) -> TranscriptionResult:
    """
    Transcribe audio to text.

    Args:
        request: Transcription request with base64 audio

    Returns:
        Transcription result with text and language
    """
    try:
        stt_service = get_stt_service()
        result = stt_service.transcribe(
            audio_base64=request.audio,
            language=request.language,
        )

        return TranscriptionResult(**result)

    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(e)}",
        )
