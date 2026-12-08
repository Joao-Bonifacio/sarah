"""Microphone detection service (ported from tools/desktop/src/microphone.py)."""
import sounddevice as sd
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

MIC_CACHE_FILE = Path(__file__).parent.parent / ".mic_device"

def detect_best_device() -> tuple[int, str, str]:
    """
    Detect best microphone device.
    Returns: (device_index, device_name, host_api_name)
    """
    devices = sd.query_devices()
    
    # Priority: "default" in name, then first input device
    best = None
    for idx, dev in enumerate(devices):
        if dev['max_input_channels'] > 0:
            name = dev['name'].lower()
            if 'default' in name and not best:
                best = (idx, dev['name'], sd.query_hostapis(dev['hostapi'])['name'])
            elif not best:
                best = (idx, dev['name'], sd.query_hostapis(dev['hostapi'])['name'])
    
    if not best:
        raise RuntimeError("No input device found")
    
    logger.info(f"Detected microphone: {best[1]} (index {best[0]})")
    return best

def get_cached_device() -> str | None:
    """Get cached device name."""
    if MIC_CACHE_FILE.exists():
        return MIC_CACHE_FILE.read_text().strip()
    return None

def cache_device(device_name: str):
    """Cache device name."""
    MIC_CACHE_FILE.write_text(device_name)
