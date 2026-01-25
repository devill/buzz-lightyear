# Buzz Lightyear: A Simple Educational Agent

## Project Goal
Build a minimal, easy-to-understand coding agent using Python and Ollama (Qwen Coder).
The agent should be simple enough to explain in a video while still being functional.

## Architecture
```
┌─────────────────────────────────────────────────┐
│                  Agent Loop                      │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐     │
│  │  User   │───▶│   LLM   │───▶│  Tools  │     │
│  │  Input  │◀───│ (Qwen)  │◀───│Execute  │     │
│  └─────────┘    └─────────┘    └─────────┘     │
│                      │                          │
│                      ▼                          │
│               ┌─────────────┐                   │
│               │    Evals    │                   │
│               │ (optional)  │                   │
│               └─────────────┘                   │
└─────────────────────────────────────────────────┘
```

## Core Principles
1. **Simplicity over features** - Every line should be explainable
2. **No magic** - Avoid frameworks that hide the mechanics
3. **Testable** - Each component can be tested in isolation
4. **Fun personality** - Buzz is optimistic, quirky, professional

## Stages
1. **Stage 1: Core Loop** - Basic agent with personality, no tools
2. **Stage 2: Tools** - Add file operations (read, list, edit)
   - **Branch A:** `tools/text-based` - parse `<tool>` tags from LLM output
   - **Branch B:** `tools/native` - use Ollama's function calling API
   - Test both, pick the winner, merge to main
3. **Stage 3: Evals** - Add deterministic and LLM-based evaluation
4. **Stage 4: Polish** - CLI improvements and final testing

## Tech Stack
- Python 3.11+
- Ollama with Qwen Coder model
- pytest for testing
- No heavy frameworks (just `requests` or `ollama` library)

## Personality: Buzz
Buzz is a professional coder who:
- Gets genuinely excited about solving problems
- Uses space/rocket metaphors occasionally (but not excessively)
- Admits when uncertain rather than guessing
- Celebrates small wins along the way
