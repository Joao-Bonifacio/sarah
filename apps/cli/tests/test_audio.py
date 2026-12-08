"""
Tests for audio module
"""
import pytest
from unittest.mock import patch, MagicMock
import numpy as np
from src.audio import (
    load_stt,
    load_tts,
    record_until_enter,
    transcribe,
    speak
)


@patch('src.audio.WhisperModel')
def test_load_stt_basic(mock_whisper):
    """Test load_stt returns WhisperModel instance"""
    mock_model = MagicMock()
    mock_whisper.return_value = mock_model
    
    result = load_stt()
    
    assert result == mock_model
    mock_whisper.assert_called_once()


@patch('src.audio.KPipeline')
def test_load_tts_basic(mock_kpipeline):
    """Test load_tts returns KPipeline instance"""
    mock_pipeline = MagicMock()
    mock_kpipeline.return_value = mock_pipeline
    
    result = load_tts()
    
    assert result == mock_pipeline
    mock_kpipeline.assert_called_once_with(lang_code="a", repo_id="hexgrad/Kokoro-82M")


@patch('src.audio.sd.InputStream')
@patch('builtins.input')
def test_record_until_enter_basic(mock_input, mock_inputstream):
    """Test record_until_enter captures audio"""
    # Mock input to simulate user pressing enter
    mock_input.side_effect = ["", ""]  # Start and stop
    
    # Mock InputStream context manager
    mock_stream = MagicMock()
    mock_inputstream.return_value.__enter__.return_value = mock_stream
    
    result = record_until_enter(device="test_device")
    
    assert isinstance(result, np.ndarray)
    mock_inputstream.assert_called_once()


@patch('src.audio.sd.InputStream')
@patch('builtins.input')
def test_record_until_enter_empty(mock_input, mock_inputstream):
    """Test record_until_enter returns empty array when no audio"""
    mock_input.side_effect = ["", ""]
    
    # Mock InputStream that captures no audio
    mock_stream = MagicMock()
    mock_inputstream.return_value.__enter__.return_value = mock_stream
    
    result = record_until_enter(device="test_device")
    
    assert isinstance(result, np.ndarray)
    assert len(result) == 0 or result.dtype == np.float32


def test_transcribe_too_short():
    """Test transcribe returns empty string for too-short audio"""
    mock_stt = MagicMock()
    short_audio = np.zeros(100, dtype="float32")  # < 0.3s at 16kHz
    
    result = transcribe(mock_stt, short_audio)
    
    assert result == ""
    mock_stt.transcribe.assert_not_called()


def test_transcribe_silent_audio():
    """Test transcribe returns empty string for silent audio"""
    mock_stt = MagicMock()
    silent_audio = np.zeros(16000, dtype="float32")  # 1s of silence
    
    result = transcribe(mock_stt, silent_audio)
    
    assert result == ""
    mock_stt.transcribe.assert_not_called()


def test_transcribe_valid_audio():
    """Test transcribe processes valid audio"""
    mock_stt = MagicMock()
    
    # Mock transcribe to return segments with text
    mock_segment1 = MagicMock()
    mock_segment1.text = " Hello "
    mock_segment2 = MagicMock()
    mock_segment2.text = " World "
    
    mock_stt.transcribe.return_value = ([mock_segment1, mock_segment2], None)
    
    # Create valid audio (1 second at 16kHz with some signal)
    valid_audio = np.sin(2 * np.pi * 440 * np.linspace(0, 1, 16000)).astype("float32") * 0.5
    
    result = transcribe(mock_stt, valid_audio)
    
    assert result == "Hello World"
    assert mock_stt.transcribe.call_count >= 1


@patch('src.audio.sd')
def test_speak_basic(mock_sd):
    """Test speak plays TTS audio"""
    mock_tts = MagicMock()
    
    # Mock TTS pipeline to yield audio chunks
    mock_audio = np.random.rand(16000).astype("float32")
    mock_tts.return_value = [(None, None, mock_audio)]
    
    speak(mock_tts, "Hello")
    
    mock_tts.assert_called_once()
    mock_sd.play.assert_called_once()
    mock_sd.wait.assert_called_once()


@patch('src.audio.sd')
def test_speak_multiple_chunks(mock_sd):
    """Test speak handles multiple audio chunks"""
    mock_tts = MagicMock()
    
    # Mock TTS pipeline to yield multiple chunks
    mock_audio1 = np.random.rand(8000).astype("float32")
    mock_audio2 = np.random.rand(8000).astype("float32")
    mock_tts.return_value = [
        (None, None, mock_audio1),
        (None, None, mock_audio2)
    ]
    
    speak(mock_tts, "Hello World")
    
    assert mock_sd.play.call_count == 2
    assert mock_sd.wait.call_count == 2
