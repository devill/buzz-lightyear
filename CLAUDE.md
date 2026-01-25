# Buzz Lightyear - Project Notes

## Overview
Simple educational coding agent using Python + Ollama (qwen2.5-coder:7b).
Meant to be clear enough to explain in a video.

## Commands
- Run agent: `python main.py`
- Run tests: `pytest`
- Run evals: `python -m buzz.evals.runner evals/`

## Architecture
LLM + loop + tools. No frameworks, just plain Python.
See `plans/00-overview.md` for full architecture.

## Gotchas
- Tool calling: Using text-based format (`<tool>` tags) for simplicity
- Ollama must be running: `ollama serve`
- Model: qwen2.5-coder:7b (already pulled)
