import sys
import time

import numpy as np
import sounddevice as sd

from .config import (
    SAMPLE_RATE,
    MIC_TEST_SECONDS,
    MIC_MIN_LEVEL,
    MIC_CACHE_FILE,
    INPUT_DEVICE,
)


def measure_level(index: int, seconds: float):
    chunks = []

    def callback(indata, frames, time_info, status):
        chunks.append(indata.copy())

    try:
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                            device=index, callback=callback):
            time.sleep(seconds)
    except Exception:
        return None

    if not chunks:
        return None
    audio = np.concatenate(chunks).flatten()
    return float(np.sqrt(np.mean(audio ** 2)))


def find_microphone():
    hostapis = sd.query_hostapis()
    preferred, others = [], []
    for index, device in enumerate(sd.query_devices()):
        name = device["name"].lower()
        if device["max_input_channels"] < 1:
            continue
        if "monitor" in name or "hdmi" in name:
            continue
        if hostapis[device["hostapi"]]["name"] == "PulseAudio":
            continue
        group = preferred if name in ("default", "pipewire", "pulse") else others
        group.append((index, device["name"]))

    print("\nAuto-detecting your microphone.")
    print("Please keep talking (say anything, e.g. count from one to twenty)...\n")

    best = None
    for group in (preferred, others):
        for index, name in group:
            level = measure_level(index, MIC_TEST_SECONDS)
            if level is None:
                continue
            print(f"  [{index:>2}] level {level:.4f}  {name}")
            if best is None or level > best[1]:
                best = (index, level, name)
        if best is not None and best[1] >= MIC_MIN_LEVEL:
            break

    if best is None or best[1] < MIC_MIN_LEVEL:
        print("\nNo microphone picked up any sound. Check that it isn't muted "
              "(Settings > Sound > Input, or alsamixer). Using the system default.")
        return None

    print(f"\nUsing: [{best[0]}] {best[2]}")
    MIC_CACHE_FILE.write_text(best[2])
    return best[0]


def resolve_input_device():
    if INPUT_DEVICE != "auto":
        return INPUT_DEVICE

    if "--detect-mic" not in sys.argv and MIC_CACHE_FILE.exists():
        cached_name = MIC_CACHE_FILE.read_text().strip()
        for index, device in enumerate(sd.query_devices()):
            if device["name"] == cached_name and device["max_input_channels"] > 0:
                print(f"Using saved microphone: [{index}] {cached_name}")
                return index

    return find_microphone()
