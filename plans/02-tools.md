# Stage 2: Tool System

## Goal
Add the ability for Buzz to use tools (read files, list directories, edit files).
This is where the agent becomes actually useful.

## Branch Strategy

We'll implement TWO approaches in **separate branches** to compare:

```
main (Stage 1 complete)
├── tools/text-based    # Approach A: parse <tool> tags
└── tools/native        # Approach B: Ollama function calling
```

After testing both, pick the winner and merge to main.
This keeps each implementation simple - no mode switching or abstraction layers.

## New/Modified Files (same structure, different implementation)

```
src/buzz/
├── tools/
│   ├── __init__.py
│   ├── registry.py       # Tool definitions
│   ├── read_file.py
│   ├── list_files.py
│   └── edit_file.py
├── agent.py              # Modified to handle tool calls
└── llm.py                # Modified for tool support
```

## The Tool Loop

The key insight: when LLM wants to use a tool, we:
1. Parse the tool call from LLM response
2. Execute the tool
3. Send result back to LLM
4. Let LLM continue (might call more tools or respond to user)

```
User Input
    │
    ▼
┌─────────────┐
│  Send to    │
│    LLM      │◀────────────────┐
└──────┬──────┘                 │
       │                        │
       ▼                        │
┌─────────────┐    Yes    ┌─────┴─────┐
│ Tool call?  │──────────▶│  Execute  │
└──────┬──────┘           │   Tool    │
       │ No               └───────────┘
       ▼
┌─────────────┐
│   Return    │
│  Response   │
└─────────────┘
```

## Tool Definition Format

Keep it simple - each tool is a dict:

```python
{
    "name": "read_file",
    "description": "Read contents of a file at the given path",
    "parameters": {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "File path to read"}
        },
        "required": ["path"]
    },
    "execute": read_file_fn  # The actual function
}
```

## Tools to Implement

### read_file
- Input: path (string)
- Output: file contents or error message
- Simple: `Path(path).read_text()`

### list_files
- Input: path (string, defaults to ".")
- Output: list of files/dirs (dirs marked with /)
- Simple: `os.listdir()` with type markers

### edit_file
- Input: path, old_text, new_text
- Output: success message or error
- Does string replacement, creates file if needed

## Two Approaches to Tool Calling

### Approach A: Text-Based (Prompt Engineering)

The LLM outputs structured text that we parse:

```
I'll read that file for you!

<tool>read_file</tool>
<params>{"path": "main.py"}</params>
```

**Pros:**
- Very transparent - you can see exactly what the LLM outputs
- Easy to explain in a video
- Works with any LLM (no special API needed)

**Cons:**
- Relies on LLM following format consistently
- Need to handle malformed output
- System prompt overhead

**Implementation:**
```python
def parse_tool_call(response: str) -> tuple[str, dict] | None:
    """Extract tool name and params from response text."""
    tool_match = re.search(r'<tool>(\w+)</tool>', response)
    params_match = re.search(r'<params>({.*?})</params>', response, re.DOTALL)
    if tool_match and params_match:
        return tool_match.group(1), json.loads(params_match.group(1))
    return None
```

### Approach B: Native Function Calling (Ollama API)

Use Ollama's built-in tool/function calling:

```python
response = ollama.chat(
    model="qwen2.5-coder:7b",
    messages=messages,
    tools=[{
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read contents of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"}
                },
                "required": ["path"]
            }
        }
    }]
)

# Tool calls come back structured:
if response.message.tool_calls:
    for call in response.message.tool_calls:
        name = call.function.name
        args = call.function.arguments
```

**Pros:**
- More reliable parsing (API handles it)
- Standard format used by OpenAI, Anthropic, etc.
- Better structured error handling

**Cons:**
- More "magic" - harder to see what's happening
- Depends on Ollama/model supporting it well

### Comparison Criteria

After implementing both branches, test with these scenarios:
1. "Read the file main.py" - basic single tool
2. "List files, then read the README" - multi-tool sequence
3. "Create a hello.py that prints hello" - edit tool
4. Malformed requests - how does each handle confusion?

**Pick the branch that:**
- Works reliably with Qwen (doesn't hallucinate tool format)
- Is easier to explain in a video
- Has simpler code

## Tests

### test_tools.py (shared by both branches)
- Test each tool individually
- Test with valid inputs
- Test with invalid inputs (missing file, etc.)
- Test edit_file creates new files

### test_tool_calling.py (branch-specific)
**Text-based branch:**
- Test parsing valid `<tool>` tags
- Test handling malformed/missing tags
- Test extracting text before/after tool call

**Native branch:**
- Test formatting tools for Ollama API
- Test parsing tool_calls from response

### test_agent_with_tools.py
- Test that agent detects and executes tool calls
- Test multi-tool sequences
- Test error handling

## Definition of Done (per branch)
- [ ] Buzz can read files when asked
- [ ] Buzz can list directory contents
- [ ] Buzz can edit/create files
- [ ] Tool errors are handled gracefully
- [ ] All tests pass

## Definition of Done (Stage 2 complete)
- [ ] Both branches implemented and tested
- [ ] Manual comparison done with Qwen
- [ ] Winner merged to main
