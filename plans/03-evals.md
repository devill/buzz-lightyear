# Stage 3: Evaluation System

## Goal
Add the ability to evaluate Buzz's work - both with deterministic scripts
and with LLM-based judges. This helps ensure quality and enables improvement.

## New Files

```
src/buzz/
├── evals/
│   ├── __init__.py
│   ├── runner.py         # Runs evals and collects results
│   ├── deterministic.py  # Script-based checks
│   └── llm_judge.py      # LLM-based evaluation
tests/
├── test_evals.py
evals/                     # Example eval definitions
├── simple_math.yaml
└── file_creation.yaml
```

## Two Types of Evals

### 1. Deterministic Evals
Scripted checks that verify specific outcomes:

```python
class DeterministicEval:
    def check_file_exists(self, path: str) -> bool:
        """Did the agent create the expected file?"""

    def check_file_contains(self, path: str, content: str) -> bool:
        """Does the file contain expected content?"""

    def check_output_matches(self, output: str, pattern: str) -> bool:
        """Does agent output match a regex pattern?"""

    def run_command(self, cmd: str) -> tuple[int, str]:
        """Run a command and check exit code/output."""
```

### 2. LLM Judge Evals
Use another LLM to evaluate quality:

```python
class LLMJudge:
    def evaluate(self, task: str, agent_output: str, criteria: list[str]) -> dict:
        """
        Ask an LLM to judge the agent's work.
        Returns scores and reasoning for each criterion.
        """
```

Criteria examples:
- "Did the agent complete the requested task?"
- "Is the code correct and functional?"
- "Did the agent explain its reasoning clearly?"
- "Did the agent ask for clarification when needed?"

## Eval Definition Format

Simple YAML for defining evals:

```yaml
name: "Create Hello World"
description: "Agent should create a hello world program"

setup:
  - cmd: "rm -f hello.py"  # Clean slate

task: "Create a Python file called hello.py that prints 'Hello, World!'"

checks:
  deterministic:
    - type: file_exists
      path: hello.py
    - type: file_contains
      path: hello.py
      content: "print"
    - type: command_succeeds
      cmd: "python hello.py"
    - type: output_contains
      cmd: "python hello.py"
      expected: "Hello, World!"

  llm_judge:
    criteria:
      - "The code is idiomatic Python"
      - "The agent explained what it was doing"
```

## Integration with Agent

Evals can run in two modes:

### Batch Mode (CI/Testing)
```python
runner = EvalRunner(agent)
results = runner.run_all("evals/")
print(results.summary())
```

### Interactive Mode (During Development)
After each agent task, optionally run relevant evals:

```python
if config.run_evals:
    feedback = runner.quick_check(task, agent_output)
    if feedback.issues:
        agent.add_feedback(feedback)  # Agent can learn from it
```

## Tests

### test_deterministic.py
- Test file_exists check
- Test file_contains check
- Test command execution
- Test pattern matching

### test_llm_judge.py
- Test with mock LLM
- Test criteria parsing
- Test score aggregation

### test_runner.py
- Test loading evals from YAML
- Test running eval suite
- Test result reporting

## Definition of Done
- [ ] Can define evals in YAML
- [ ] Deterministic checks work (file, command, pattern)
- [ ] LLM judge can evaluate agent output
- [ ] Eval runner produces clear pass/fail results
- [ ] Example evals included
- [ ] All tests pass
