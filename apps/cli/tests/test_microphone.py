"""
Tests for microphone module
"""
import pytest
from unittest.mock import patch, MagicMock, mock_open
from pathlib import Path
import numpy as np
from src.microphone import (
    measure_level,
    find_microphone,
    resolve_input_device
)
from src.config import MIC_CACHE_FILE


@patch('src.microphone.sd.InputStream')
@patch('src.microphone.time.sleep')
def test_measure_level_basic(mock_sleep, mock_inputstream):
    """Test measure_level returns valid RMS level"""
    # Mock InputStream context manager that captures audio via callback
    mock_stream = MagicMock()
    mock_inputstream.return_value.__enter__.return_value = mock_stream
    
    # Simulate callback being called with audio data
    def side_effect(*args, **kwargs):
        callback = kwargs.get('callback')
        if callback:
            # Simulate audio chunk
            audio_chunk = np.random.rand(1024, 1).astype('float32') * 0.5
            callback(audio_chunk, 1024, None, None)
        return mock_stream
    
    mock_inputstream.side_effect = side_effect
    
    level = measure_level(0, seconds=1.0)
    
    assert isinstance(level, float)
    assert 0 <= level <= 1.0
    mock_sleep.assert_called_once_with(1.0)


@patch('src.microphone.sd.InputStream')
@patch('src.microphone.time.sleep')
def test_measure_level_exception(mock_sleep, mock_inputstream):
    """Test measure_level returns None on device error"""
    # Simulate device error
    mock_inputstream.side_effect = Exception("Device not available")
    
    level = measure_level(0, seconds=1.0)
    
    assert level is None


@patch('src.microphone.sd')
@patch('src.microphone.measure_level')
def test_find_microphone_success(mock_measure, mock_sd):
    """Test find_microphone returns best device index"""
    # Mock sounddevice.query_devices to return test devices
    mock_sd.query_devices.return_value = [
        {'name': 'Mic 1', 'max_input_channels': 1, 'hostapi': 0},
        {'name': 'Mic 2', 'max_input_channels': 2, 'hostapi': 0},
        {'name': 'Speaker', 'max_input_channels': 0, 'hostapi': 0}
    ]
    mock_sd.query_hostapis.return_value = [{'name': 'ALSA'}]
    
    # Mock measure_level to return higher level for second device
    mock_measure.side_effect = [0.3, 0.7]  # RMS levels
    
    with patch('builtins.print'):  # Suppress output
        result = find_microphone()
    
    assert result == 1  # Returns index only, not tuple
    assert mock_measure.call_count == 2  # Only input devices tested


@patch('src.microphone.sd')
@patch('src.microphone.measure_level')
def test_find_microphone_no_valid_devices(mock_measure, mock_sd):
    """Test find_microphone returns None when no devices pick up sound"""
    mock_sd.query_devices.return_value = [
        {'name': 'Mic 1', 'max_input_channels': 1, 'hostapi': 0}
    ]
    mock_sd.query_hostapis.return_value = [{'name': 'ALSA'}]
    
    # Mock measure_level to return low level (below MIC_MIN_LEVEL)
    mock_measure.return_value = 0.001  # Very low level
    
    with patch('builtins.print'):
        result = find_microphone()
    
    assert result is None


def test_resolve_input_device_default():
    """Test resolve_input_device returns valid device or None"""
    # This tests actual default behavior without complex mocking
    result = resolve_input_device()
    
    # Result should be int (device index), str (device name), or None
    assert result is None or isinstance(result, (int, str))


@patch('src.microphone.find_microphone')
def test_resolve_input_device_no_cache(mock_find):
    """Test resolve_input_device finds device when no cache"""
    mock_find.return_value = 1
    
    with patch.object(Path, 'exists', return_value=False):
        with patch('sys.argv', []):
            result = resolve_input_device()
    
    assert result == 1
    mock_find.assert_called_once()


@patch('src.microphone.find_microphone')
def test_resolve_input_device_prefers_config(mock_find):
    """Test resolve_input_device prefers INPUT_DEVICE config over cache"""
    with patch('src.microphone.INPUT_DEVICE', 'Configured Device'):
        result = resolve_input_device()
    
    assert result == 'Configured Device'
    mock_find.assert_not_called()


@patch('src.microphone.sd')
@patch('src.microphone.find_microphone')
def test_resolve_input_device_detect_mic_flag(mock_find, mock_sd):
    """Test resolve_input_device with --detect-mic flag ignores cache"""
    mock_find.return_value = 2
    
    with patch.object(Path, 'exists', return_value=True):
        with patch('sys.argv', ['sarah.py', '--detect-mic']):
            result = resolve_input_device()
    
    assert result == 2
    mock_find.assert_called_once()
