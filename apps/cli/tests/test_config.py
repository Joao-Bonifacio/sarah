"""
Tests for config module
"""
import pytest
from pathlib import Path
from src.config import (
    LLM_MODEL,
    WHISPER_MODEL,
    MAX_HISTORY_MESSAGES,
    SYSTEM_PROMPT,
    MIC_CACHE_FILE
)


def test_llm_model_configured():
    """Test that LLM model is configured"""
    assert LLM_MODEL is not None
    assert isinstance(LLM_MODEL, str)
    assert len(LLM_MODEL) > 0


def test_whisper_model_configured():
    """Test that Whisper model is configured"""
    assert WHISPER_MODEL is not None
    assert isinstance(WHISPER_MODEL, str)
    assert len(WHISPER_MODEL) > 0


def test_max_history_messages_valid():
    """Test that MAX_HISTORY_MESSAGES is a positive integer"""
    assert isinstance(MAX_HISTORY_MESSAGES, int)
    assert MAX_HISTORY_MESSAGES > 0
    assert MAX_HISTORY_MESSAGES <= 20  # Reasonable upper bound


def test_system_prompt_configured():
    """Test that system prompt is configured"""
    assert SYSTEM_PROMPT is not None
    assert isinstance(SYSTEM_PROMPT, str)
    assert len(SYSTEM_PROMPT) > 0
    assert "Sarah" in SYSTEM_PROMPT  # Should mention the assistant's name


def test_mic_cache_file_path():
    """Test that MIC_CACHE_FILE is a valid Path"""
    assert isinstance(MIC_CACHE_FILE, Path)
    assert MIC_CACHE_FILE.name == ".mic_device"
