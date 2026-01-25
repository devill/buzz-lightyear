# Stage 1: Core Agent Loop

## Goal
Build the simplest possible agent that can have a conversation with the LLM.
No tools yet - just the bare loop and personality.

## Files to Create

```
buzz-lightyear/
├── src/
│   └── buzz/
│       ├── __init__.py
│       ├── agent.py      # The main Agent class
│       ├── llm.py        # Ollama client wrapper
│       └── personality.py # System prompt & personality
├── tests/
│   ├── __init__.py
│   ├── test_agent.py
│   └── test_llm.py
├── main.py               # Entry point
├── pyproject.toml
└── requirements.txt
```

## Components

### 1. LLM Client (`llm.py`)
Simple wrapper around Ollama's HTTP API.

```python
# Core function signature
def chat(messages: list[dict], model: str = "qwen2.5-coder") -> str:
    """Send messages to Ollama, return assistant response."""
```

### 2. Personality (`personality.py`)
System prompt that defines Buzz's character.

```python
SYSTEM_PROMPT = """You are Buzz, a coding assistant...
- Professional but quirky
- Optimistic and excited about problems
- Uses occasional space metaphors
- Admits uncertainty honestly
"""
```

### 3. Agent (`agent.py`)
The core loop - this is the heart of the agent.

```python
class Agent:
    def __init__(self, llm_client):
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def run(self, user_input: str) -> str:
        """Add user message, get response, return it."""
        self.messages.append({"role": "user", "content": user_input})
        response = self.llm_client.chat(self.messages)
        self.messages.append({"role": "assistant", "content": response})
        return response
```

## Tests

### test_llm.py
- Test that chat() returns a string
- Test that it handles connection errors gracefully
- Test with a mock/fake for CI (when Ollama not available)

### test_agent.py
- Test that agent maintains conversation history
- Test that system prompt is included
- Test multiple turns of conversation

## Definition of Done
- [ ] `python main.py` starts a REPL conversation with Buzz
- [ ] Buzz responds with personality (test by asking "who are you?")
- [ ] All tests pass
- [ ] Code is under 100 lines total (excluding tests)
