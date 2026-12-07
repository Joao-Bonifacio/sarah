import ollama
from .config import LLM_MODEL


def chat(history: list) -> str:
    response = ollama.chat(
        model=LLM_MODEL,
        messages=history,
        options={"temperature": 0.7, "num_predict": 200},
    )
    return response["message"]["content"].strip()
