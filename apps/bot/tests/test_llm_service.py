"""Tests for LLM service."""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from app.services.llm_service import LLMService, get_llm_service, MAX_HISTORY_MESSAGES


def test_prepare_chat_context_empty_history():
    """Test context preparation with no history."""
    service = LLMService()
    
    messages = service.prepare_chat_context("Hello", [])
    
    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"


def test_prepare_chat_context_with_history():
    """Test context preparation with history."""
    service = LLMService()
    history = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"}
    ]
    
    messages = service.prepare_chat_context("How are you?", history)
    
    assert len(messages) == 3
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert messages[2]["role"] == "user"
    assert messages[2]["content"] == "How are you?"


def test_prepare_chat_context_truncates_long_history():
    """Test context truncation to MAX_HISTORY_MESSAGES."""
    service = LLMService()
    # Create 15 messages (should truncate to last 10)
    history = []
    for i in range(15):
        history.append({"role": "user" if i % 2 == 0 else "assistant", "content": f"Message {i}"})
    
    messages = service.prepare_chat_context("New message", history)
    
    # Should have last 10 from history + 1 new = 11 total
    assert len(messages) == MAX_HISTORY_MESSAGES + 1
    # First message should be from truncated history (message 5)
    assert messages[0]["content"] == "Message 5"
    # Last should be new message
    assert messages[-1]["content"] == "New message"


def test_chat_success():
    """Test successful chat completion."""
    service = LLMService()
    
    mock_response = {
        "message": {
            "content": "I'm doing well, thanks!"
        }
    }
    
    with patch.object(service.client, 'chat', return_value=mock_response):
        response = service.chat("How are you?", [])
        
        assert response == "I'm doing well, thanks!"
        service.client.chat.assert_called_once()


def test_chat_with_history():
    """Test chat with conversation history."""
    service = LLMService()
    history = [{"role": "user", "content": "Hi"}]
    
    mock_response = {"message": {"content": "Response"}}
    
    with patch.object(service.client, 'chat', return_value=mock_response):
        service.chat("Follow up", history)
        
        call_args = service.client.chat.call_args[1]
        assert len(call_args["messages"]) == 2


@pytest.mark.asyncio
async def test_chat_stream_success():
    """Test successful streaming chat."""
    service = LLMService()
    
    # Mock async generator
    async def mock_stream():
        yield {"message": {"content": "Hello "}}
        yield {"message": {"content": "world"}}
    
    with patch.object(service.client, 'chat', return_value=mock_stream()):
        chunks = []
        async for chunk in service.chat_stream("Test", []):
            chunks.append(chunk)
        
        assert chunks == ["Hello ", "world"]


@pytest.mark.asyncio
async def test_chat_stream_handles_done_message():
    """Test stream filters out done messages."""
    service = LLMService()
    
    async def mock_stream():
        yield {"message": {"content": "Hello"}}
        yield {"done": True}
        yield {"message": {"content": "world"}}
    
    with patch.object(service.client, 'chat', return_value=mock_stream()):
        chunks = []
        async for chunk in service.chat_stream("Test", []):
            chunks.append(chunk)
        
        assert chunks == ["Hello", "world"]


def test_get_llm_service_singleton():
    """Test LLM service singleton pattern."""
    service1 = get_llm_service()
    service2 = get_llm_service()
    
    assert service1 is service2
