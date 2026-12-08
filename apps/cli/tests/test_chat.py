"""
Tests for chat module
"""
import pytest
from unittest.mock import patch, MagicMock
import sys


@patch('src.chat.ollama')
@patch('src.chat._start_ollama')
def test_chat_basic_response(mock_start, mock_ollama):
    """Test basic chat response"""
    # Mock ollama.chat response
    mock_ollama.chat.return_value = {
        'message': {'content': 'Hello! How can I help you?'}
    }
    
    # Import after mocking to avoid actual Ollama startup
    from src.chat import chat
    
    history = [
        {'role': 'user', 'content': 'Hi'}
    ]
    
    response = chat(history)
    
    assert response == 'Hello! How can I help you?'
    mock_ollama.chat.assert_called_once()
    call_args = mock_ollama.chat.call_args
    assert call_args[1]['model'] == 'qwen2.5:7b-instruct'
    assert len(call_args[1]['messages']) == 1


@patch('src.chat.ollama')
@patch('src.chat._start_ollama')
def test_chat_with_history(mock_start, mock_ollama):
    """Test chat with conversation history"""
    mock_ollama.chat.return_value = {
        'message': {'content': 'The weather is nice today!'}
    }
    
    from src.chat import chat
    
    history = [
        {'role': 'user', 'content': 'Hello'},
        {'role': 'assistant', 'content': 'Hi there!'},
        {'role': 'user', 'content': 'How is the weather?'}
    ]
    
    response = chat(history)
    
    assert response == 'The weather is nice today!'
    call_args = mock_ollama.chat.call_args
    assert len(call_args[1]['messages']) == 3


@patch('src.chat.ollama')
@patch('src.chat._start_ollama')
def test_chat_respects_temperature(mock_start, mock_ollama):
    """Test that chat uses correct temperature setting"""
    mock_ollama.chat.return_value = {
        'message': {'content': 'Response'}
    }
    
    from src.chat import chat
    
    history = [{'role': 'user', 'content': 'Test'}]
    chat(history)
    
    call_args = mock_ollama.chat.call_args
    assert 'options' in call_args[1]
    assert call_args[1]['options']['temperature'] == 0.7
