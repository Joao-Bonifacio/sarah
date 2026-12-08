"""Tests for STT service."""
import pytest
import base64
from unittest.mock import patch, MagicMock
from app.services.stt_service import STTService, get_stt_service


@pytest.fixture
def mock_whisper_model():
    """Mock Faster Whisper model."""
    model = MagicMock()
    # Mock transcribe returns generator with segments
    segment = MagicMock()
    segment.text = "Hello world"
    model.transcribe.return_value = ([segment], {"language": "en"})
    return model


def test_load_model():
    """Test STT model loading."""
    service = STTService()
    
    with patch('app.services.stt_service.WhisperModel') as MockModel:
        mock_model = MagicMock()
        MockModel.return_value = mock_model
        
        service.load_model()
        
        MockModel.assert_called_once()
        assert service.model == mock_model


def test_transcribe_success(mock_whisper_model):
    """Test successful transcription."""
    service = STTService()
    service.model = mock_whisper_model
    
    # Create valid audio base64 (minimal WAV header + silence)
    audio_data = b'\x00' * 100
    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
    
    result = service.transcribe(audio_base64)
    
    assert result["text"] == "Hello world"
    assert result["language"] == "en"
    assert "confidence" in result


def test_transcribe_with_language(mock_whisper_model):
    """Test transcription with specified language."""
    service = STTService()
    service.model = mock_whisper_model
    
    audio_data = b'\x00' * 100
    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
    
    result = service.transcribe(audio_base64, language="pt")
    
    mock_whisper_model.transcribe.assert_called_once()
    call_kwargs = mock_whisper_model.transcribe.call_args[1]
    assert call_kwargs.get("language") == "pt"


def test_transcribe_invalid_base64():
    """Test transcription with invalid base64."""
    service = STTService()
    service.model = MagicMock()
    
    with pytest.raises(Exception):
        service.transcribe("invalid-base64")


def test_get_stt_service_singleton():
    """Test STT service singleton pattern."""
    service1 = get_stt_service()
    service2 = get_stt_service()
    
    assert service1 is service2
