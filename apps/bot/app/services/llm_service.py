"""Large Language Model service using Ollama."""
import logging
from typing import AsyncIterator, Optional

import ollama

from ..config import settings

logger = logging.getLogger(__name__)

# Maximum number of messages to keep in context window
MAX_HISTORY_MESSAGES = 10


class LLMService:
    """LLM service using Ollama."""

    def __init__(self):
        """Initialize LLM service."""
        self.client = ollama.Client(host=settings.ollama_host)
        self.model = "llama2"  # Default model

    def prepare_chat_context(
        self, current_message: str, history: list[dict]
    ) -> list[dict]:
        """
        Prepare chat context with limited history.

        Args:
            current_message: Current user message
            history: List of previous messages

        Returns:
            List of messages for chat context
        """
        # Truncate history to last N messages
        recent_history = (
            history[-MAX_HISTORY_MESSAGES:] if history else []
        )

        # Build messages list
        messages = []
        for msg in recent_history:
            messages.append({"role": msg["role"], "content": msg["content"]})

        # Add current message
        messages.append({"role": "user", "content": current_message})

        return messages

    def chat(self, message: str, history: Optional[list[dict]] = None) -> str:
        """
        Generate chat response (non-streaming).

        Args:
            message: User message
            history: Optional conversation history

        Returns:
            Assistant response text
        """
        messages = self.prepare_chat_context(message, history or [])

        logger.info(f"Sending chat request to Ollama (model: {self.model})")
        response = self.client.chat(model=self.model, messages=messages)

        return response["message"]["content"]

    async def chat_stream(
        self, message: str, history: Optional[list[dict]] = None
    ) -> AsyncIterator[str]:
        """
        Generate streaming chat response.

        Args:
            message: User message
            history: Optional conversation history

        Yields:
            Response text chunks
        """
        messages = self.prepare_chat_context(message, history or [])

        logger.info(
            f"Sending streaming chat request to Ollama (model: {self.model})"
        )

        # Ollama client.chat with stream=True returns iterator
        stream = self.client.chat(
            model=self.model, messages=messages, stream=True
        )

        for chunk in stream:
            if "message" in chunk and "content" in chunk["message"]:
                yield chunk["message"]["content"]


# Global service instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get or create LLM service singleton."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
