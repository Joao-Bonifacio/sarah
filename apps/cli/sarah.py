#!/usr/bin/env python3
import sys
import sounddevice as sd

from src.config import TUTOR_NAME, MAX_HISTORY_MESSAGES, SYSTEM_PROMPT
from src.microphone import resolve_input_device
from src.audio import load_stt, load_tts, record_until_enter, transcribe, speak
from src.chat import chat
from src.avatar import show_avatar


def main() -> None:
    if "--devices" in sys.argv:
        print(sd.query_devices())
        return

    mic = resolve_input_device()

    # Show avatar
    print("\n" + "="*50)
    show_avatar("idle", width=30)
    print("="*50)

    print("Loading models (the first run downloads them)...")
    stt = load_stt()
    tts = load_tts()

    history = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "(The call has just started. Greet me.)"},
    ]
    reply = chat(history)
    history.append({"role": "assistant", "content": reply})
    print(f"\n{TUTOR_NAME}: {reply}")
    speak(tts, reply)

    while True:
        try:
            audio = record_until_enter(mic)
        except (EOFError, KeyboardInterrupt):
            break

        text = transcribe(stt, audio)
        if not text:
            print("(I didn't catch that, try again)")
            continue
        print(f"You: {text}")

        if text.lower().strip(" .!") in {"quit", "exit", "goodbye", "bye"}:
            speak(tts, "It was great talking to you. See you next time!")
            break

        history.append({"role": "user", "content": text})
        reply = chat(history)
        history.append({"role": "assistant", "content": reply})
        print(f"\n{TUTOR_NAME}: {reply}")
        speak(tts, reply)

        if len(history) > MAX_HISTORY_MESSAGES + 1:
            history = [history[0]] + history[-MAX_HISTORY_MESSAGES:]


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
