"""Tests for TTS service."""
import pytest
from unittest.mock import patch, MagicMock
from app.services.tts_service import TTSService, get_tts_service


def test_load_model():
    """Test TTS model loading (stub)."""
    service = TTSService()
    service.load_model()
    # Stub implementation, no assertions needed yet


def test_synthesize_returns_base64_url():
    """Test synthesis returns base64 data URL."""
    service = TTSService()
    
    result = service.synthesize("Hello world", language="en")
    
    assert result.startswith("data:audio/wav;base64,")
    assert len(result) > 50  # Has actual base64 content


def test_synthesize_with_different_language():
    """Test synthesis with different language parameter."""
    service = TTSService()
    
    result_en = service.synthesize("Hello", language="en")
    result_pt = service.synthesize("Olá", language="pt")
    
    # Both should return valid data URLs (stub returns same for now)
    assert result_en.startswith("data:audio/wav;base64,")
    assert result_pt.startswith("data:audio/wav;base64,")


def test_get_tts_service_singleton():
    """Test TTS service singleton pattern."""
    service1 = get_tts_service()
    service2 = get_tts_service()
    
    assert service1 is service2
