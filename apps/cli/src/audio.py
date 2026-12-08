import os
import warnings
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from kokoro import KPipeline
from .config import (
    SAMPLE_RATE,
    TTS_SAMPLE_RATE,
    VOICE,
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE,
)

# Suppress library warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # TensorFlow
warnings.filterwarnings('ignore', category=UserWarning, module='torch')
warnings.filterwarnings('ignore', category=FutureWarning, module='torch')


def load_stt() -> WhisperModel:
    return WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE)


def load_tts() -> KPipeline:
    # Suppress Kokoro and HuggingFace warnings
    import warnings
    import logging
    logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore')
        return KPipeline(lang_code="a", repo_id='hexgrad/Kokoro-82M')


def record_until_enter(device) -> np.ndarray:
    chunks = []

    def callback(indata, frames, time, status):
        chunks.append(indata.copy())

    input("\n[ENTER] to start speaking... ")
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                        device=device, callback=callback):
        input("Recording... [ENTER] to stop ")
    if not chunks:
        return np.zeros(0, dtype="float32")
    return np.concatenate(chunks).flatten()


def transcribe(stt: WhisperModel, audio: np.ndarray) -> str:
    if len(audio) < SAMPLE_RATE * 0.3:
        return ""

    peak = float(np.max(np.abs(audio)))
    print(f"(mic level: {peak:.3f})")
    if peak < 0.01:
        print("(the microphone seems silent - try: python sarah.py --detect-mic)")
        return ""

    audio = (audio / peak * 0.9).astype("float32")

    def run(vad: bool) -> str:
        segments, _ = stt.transcribe(audio, language="en", vad_filter=vad, beam_size=5)
        return " ".join(segment.text.strip() for segment in segments).strip()

    return run(vad=True) or run(vad=False)


def speak(tts: KPipeline, text: str) -> None:
    for _, _, audio in tts(text, voice=VOICE, speed=1.0):
        samples = audio.numpy() if hasattr(audio, "numpy") else audio
        sd.play(samples, TTS_SAMPLE_RATE)
        sd.wait()
