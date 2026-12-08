"""Speech-to-Text service using Faster Whisper."""
import base64
import logging
from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel

from ..config import settings

logger = logging.getLogger(__name__)


class STTService:
    """Speech-to-Text service using Faster Whisper."""

    def __init__(self):
        """Initialize STT service."""
        self.model: Optional[WhisperModel] = None
        self.model_name = settings.whisper_model
        self.device = settings.whisper_device

    def load_model(self) -> None:
        """Load Whisper model."""
        if self.model is not None:
            return

        logger.info(f"Loading Whisper model: {self.model_name} on {self.device}")
        self.model = WhisperModel(self.model_name, device=self.device)
        logger.info("Whisper model loaded successfully")

    def transcribe(self, audio_base64: str, language: Optional[str] = None) -> dict:
        """
        Transcribe audio to text.

        Args:
            audio_base64: Base64 encoded audio data
            language: Optional language code (e.g., 'en', 'pt')

        Returns:
            dict with 'text', 'language', 'confidence' (optional)
        """
        if self.model is None:
            self.load_model()

        # Decode base64 audio
        audio_bytes = base64.b64decode(audio_base64)

        # Save to temporary file (Whisper needs file path)
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_path = tmp_file.name

        try:
            # Transcribe (model is guaranteed loaded by this point)
            assert self.model is not None
            segments, info = self.model.transcribe(
                tmp_path,
                language=language,
                beam_size=5,
                vad_filter=True,
            )

            # Collect all segments
            text_parts = []
            for segment in segments:
                text_parts.append(segment.text)

            full_text = " ".join(text_parts).strip()

            result = {
                "text": full_text,
                "language": info.language,
            }

            # Add confidence if available
            if info.language_probability:
                result["confidence"] = float(info.language_probability)

            return result

        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)


# Global service instance
_stt_service: Optional[STTService] = None


def get_stt_service() -> STTService:
    """Get or create STT service singleton."""
    global _stt_service
    if _stt_service is None:
        _stt_service = STTService()
    return _stt_service
