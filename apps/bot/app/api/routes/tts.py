"""Text-to-Speech synthesis routes."""
from fastapi import APIRouter, HTTPException
from app.models import SynthesizeRequest, SynthesizeResult
from app.services.tts_service import get_tts_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/synthesize", tags=["tts"])


@router.post("", response_model=SynthesizeResult)
async def synthesize(request: SynthesizeRequest) -> SynthesizeResult:
    """Synthesize speech from text."""
    try:
        service = get_tts_service()
        audio_url = service.synthesize(
            text=request.text,
            language=request.language
        )
        return SynthesizeResult(audio_url=audio_url)
    except Exception as e:
        logger.error(f"Speech synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
