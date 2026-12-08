"""Tests for microphone service."""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from app.services.microphone_service import (
    detect_best_device,
    get_cached_device,
    cache_device,
    MIC_CACHE_FILE
)


def test_detect_best_device_with_default():
    """Test device detection prioritizes 'default' in name."""
    mock_devices = [
        {'name': 'USB Microphone', 'max_input_channels': 1, 'hostapi': 0},
        {'name': 'Default Audio Device', 'max_input_channels': 2, 'hostapi': 0},
        {'name': 'Built-in Mic', 'max_input_channels': 1, 'hostapi': 0}
    ]
    mock_host_apis = [{'name': 'ALSA'}]
    
    with patch('sounddevice.query_devices', return_value=mock_devices), \
         patch('sounddevice.query_hostapis', return_value=mock_host_apis):
        idx, name, host = detect_best_device()
        assert idx == 1
        assert 'Default' in name
        assert host == 'ALSA'


def test_detect_best_device_fallback():
    """Test device detection falls back to first input device."""
    mock_devices = [
        {'name': 'Speaker Output', 'max_input_channels': 0, 'hostapi': 0},
        {'name': 'USB Microphone', 'max_input_channels': 1, 'hostapi': 0}
    ]
    mock_host_apis = [{'name': 'ALSA'}]
    
    with patch('sounddevice.query_devices', return_value=mock_devices), \
         patch('sounddevice.query_hostapis', return_value=mock_host_apis):
        idx, name, host = detect_best_device()
        assert idx == 1
        assert name == 'USB Microphone'


def test_detect_best_device_no_input():
    """Test device detection raises error when no input devices."""
    mock_devices = [
        {'name': 'Speaker Output', 'max_input_channels': 0, 'hostapi': 0}
    ]
    
    with patch('sounddevice.query_devices', return_value=mock_devices):
        with pytest.raises(RuntimeError, match="No input devices found"):
            detect_best_device()


def test_cache_device(tmp_path):
    """Test device caching writes device name to file."""
    cache_file = tmp_path / ".mic_device"
    
    with patch('app.services.microphone_service.MIC_CACHE_FILE', cache_file):
        cache_device("USB Microphone")
        assert cache_file.read_text() == "USB Microphone"


def test_get_cached_device(tmp_path):
    """Test cached device retrieval."""
    cache_file = tmp_path / ".mic_device"
    cache_file.write_text("Cached Mic Device")
    
    with patch('app.services.microphone_service.MIC_CACHE_FILE', cache_file):
        cached = get_cached_device()
        assert cached == "Cached Mic Device"


def test_get_cached_device_no_cache(tmp_path):
    """Test cached device returns None when cache doesn't exist."""
    cache_file = tmp_path / ".nonexistent"
    
    with patch('app.services.microphone_service.MIC_CACHE_FILE', cache_file):
        cached = get_cached_device()
        assert cached is None
