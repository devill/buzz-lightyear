# Stage 4: Polish & Final Testing

## Goal
Make Buzz ready for the video - clean CLI, good error handling,
and comprehensive tests that verify everything works together.

## Improvements

### CLI Experience

```
$ python main.py

    🚀 BUZZ LIGHTYEAR 🚀
    Your friendly coding companion
    Type 'quit' to exit, 'clear' to reset

You: What files are in this directory?

Buzz: Let me take a look! 🔭

    [Using tool: list_files]

    Here's what I found:
    - main.py
    - src/
    - tests/
    - README.md

    Anything specific you'd like to explore?

You: _
```

### Better Error Messages

```python
# Instead of raw exceptions:
try:
    result = tool.execute(params)
except FileNotFoundError:
    result = f"Hmm, I couldn't find '{path}'. Could you check the path?"
except PermissionError:
    result = f"I don't have permission to access '{path}'. Need different permissions?"
```

### Configuration

Simple config via environment or file:

```python
# config.py
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.getenv("BUZZ_MODEL", "qwen2.5-coder:7b")
RUN_EVALS = os.getenv("BUZZ_EVALS", "false").lower() == "true"
```

### Graceful Ollama Handling

```python
def check_ollama_ready():
    """Verify Ollama is running and model is available."""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags")
        models = [m["name"] for m in response.json()["models"]]
        if MODEL not in models:
            print(f"Model {MODEL} not found. Run: ollama pull {MODEL}")
            return False
        return True
    except ConnectionError:
        print("Ollama not running. Start with: ollama serve")
        return False
```

## Integration Tests

### test_integration.py

Full end-to-end tests that verify the complete flow:

```python
def test_agent_can_create_and_read_file():
    """Agent creates a file, then reads it back."""
    agent = Agent()

    # Ask to create
    agent.run("Create a file called test.txt with 'hello' in it")
    assert Path("test.txt").exists()

    # Ask to read
    response = agent.run("What's in test.txt?")
    assert "hello" in response

def test_agent_handles_errors_gracefully():
    """Agent doesn't crash on missing files."""
    agent = Agent()
    response = agent.run("Read the file nonexistent.xyz")
    assert "couldn't find" in response.lower() or "not found" in response.lower()

def test_multi_turn_conversation():
    """Agent maintains context across turns."""
    agent = Agent()
    agent.run("Remember that my favorite color is blue")
    response = agent.run("What's my favorite color?")
    assert "blue" in response.lower()
```

### test_eval_integration.py

```python
def test_eval_suite_passes():
    """Run all example evals and verify they work."""
    runner = EvalRunner(Agent())
    results = runner.run_all("evals/")

    # At least the simple ones should pass
    assert results["simple_math"].passed
    assert results["file_creation"].passed
```

## Documentation

### README.md (minimal)
```markdown
# Buzz Lightyear

A simple educational coding agent.

## Quick Start
1. Install Ollama and pull model: `ollama pull qwen2.5-coder:7b`
2. Install deps: `pip install -r requirements.txt`
3. Run: `python main.py`

## Running Tests
`pytest`

## Running Evals
`python -m buzz.evals.runner evals/`
```

## Final Checklist

- [ ] Clean, readable code throughout
- [ ] No unused imports or dead code
- [ ] Consistent style (run black/ruff)
- [ ] All tests pass
- [ ] All example evals pass
- [ ] README is accurate
- [ ] Works on fresh clone (test in new virtualenv)
- [ ] Total code under 500 lines (excluding tests)
