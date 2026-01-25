"""Tests for the LLM client module."""

import pytest
from unittest.mock import patch, Mock

from buzz.llm import chat, OllamaConnectionError


@pytest.fixture
def mock_successful_response():
    """Mock a successful Ollama API response."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "message": {
            "role": "assistant",
            "content": "Hello! I'm ready to help."
        }
    }
    return mock_response


@pytest.fixture
def mock_messages():
    """Sample messages for testing."""
    return [
        {"role": "user", "content": "Hello, Buzz!"}
    ]


class TestChat:
    """Tests for the chat function."""

    def test_returns_string_response(self, mock_successful_response, mock_messages):
        """chat() should return the assistant's response as a string."""
        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.return_value = mock_successful_response

            result = chat(mock_messages)

            assert isinstance(result, str)
            assert result == "Hello! I'm ready to help."

    def test_uses_default_model(self, mock_successful_response, mock_messages):
        """chat() should use qwen2.5-coder:7b as the default model."""
        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.return_value = mock_successful_response

            chat(mock_messages)

            call_args = mock_post.call_args
            request_body = call_args.kwargs["json"]
            assert request_body["model"] == "qwen2.5-coder:7b"

    def test_accepts_custom_model(self, mock_successful_response, mock_messages):
        """chat() should accept a custom model name."""
        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.return_value = mock_successful_response

            chat(mock_messages, model="llama3:8b")

            call_args = mock_post.call_args
            request_body = call_args.kwargs["json"]
            assert request_body["model"] == "llama3:8b"

    def test_sends_messages_to_api(self, mock_successful_response, mock_messages):
        """chat() should send the messages to the Ollama API."""
        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.return_value = mock_successful_response

            chat(mock_messages)

            call_args = mock_post.call_args
            request_body = call_args.kwargs["json"]
            assert request_body["messages"] == mock_messages
            assert request_body["stream"] is False

    def test_calls_correct_endpoint(self, mock_successful_response, mock_messages):
        """chat() should call the correct Ollama API endpoint."""
        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.return_value = mock_successful_response

            chat(mock_messages)

            call_args = mock_post.call_args
            assert call_args.args[0] == "http://localhost:11434/api/chat"


class TestConnectionErrorHandling:
    """Tests for connection error handling."""

    def test_raises_ollama_connection_error_on_connection_failure(self, mock_messages):
        """chat() should raise OllamaConnectionError when Ollama is not running."""
        import requests

        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.side_effect = requests.ConnectionError("Connection refused")

            with pytest.raises(OllamaConnectionError) as exc_info:
                chat(mock_messages)

            assert "Could not connect to Ollama" in str(exc_info.value)

    def test_raises_ollama_connection_error_on_timeout(self, mock_messages):
        """chat() should raise OllamaConnectionError on request timeout."""
        import requests

        with patch("buzz.llm.requests.post") as mock_post:
            mock_post.side_effect = requests.Timeout("Request timed out")

            with pytest.raises(OllamaConnectionError) as exc_info:
                chat(mock_messages)

            assert "Could not connect to Ollama" in str(exc_info.value)
