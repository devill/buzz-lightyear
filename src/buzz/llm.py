import requests


class OllamaConnectionError(Exception):
    pass


def chat(messages: list[dict], model: str = "qwen2.5-coder:7b") -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={"model": model, "messages": messages, "stream": False}
        )
        return response.json()["message"]["content"]

    except (requests.ConnectionError, requests.Timeout) as e:
        raise OllamaConnectionError(
            f"Could not connect to Ollama at localhost:11434. "
            f"Make sure Ollama is running with 'ollama serve'. "
            f"Original error: {e}"
        )
