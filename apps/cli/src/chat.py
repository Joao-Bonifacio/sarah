import subprocess
import time
import sys
import atexit
import ollama
from .config import LLM_MODEL

_ollama_process = None


def _start_ollama():
    """Start Ollama server in background if not already running."""
    global _ollama_process
    
    # Check if Ollama is already running
    try:
        ollama.list()
        return  # Already running
    except Exception:
        pass  # Not running, need to start
    
    # Start Ollama server
    try:
        _ollama_process = subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        
        # Wait for server to be ready (max 10 seconds)
        for _ in range(20):
            time.sleep(0.5)
            try:
                ollama.list()
                print("✓ Ollama server started")
                return
            except Exception:
                continue
        
        print("⚠ Ollama server started but not responding yet", file=sys.stderr)
    except FileNotFoundError:
        print("✗ Error: 'ollama' command not found. Please install Ollama first.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error starting Ollama: {e}", file=sys.stderr)
        sys.exit(1)


def _stop_ollama():
    """Stop Ollama server on exit if we started it."""
    global _ollama_process
    if _ollama_process:
        _ollama_process.terminate()
        try:
            _ollama_process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            _ollama_process.kill()


# Register cleanup handler
atexit.register(_stop_ollama)

# Start Ollama on module import
_start_ollama()


def chat(history: list) -> str:
    response = ollama.chat(
        model=LLM_MODEL,
        messages=history,
        options={"temperature": 0.7, "num_predict": 200},
    )
    return response["message"]["content"].strip()
