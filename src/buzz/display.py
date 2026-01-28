"""Terminal display with semantic ANSI colors.

All terminal output goes through this module - no print() calls elsewhere.
"""


class TerminalDisplay:
    _RESET = "\033[0m"
    _USER_PROMPT = 95
    _ASSISTANT_PROMPT = 96
    _TOOL_CALL = 34
    _TOOL_RESPONSE = 90
    _REMOVED = 91
    _ADDED = 92
    _ERROR = 91

    def _ansi(self, code: int, text: str) -> str:
        return f"\033[{code}m{text}{self._RESET}"

    def system(self, message: str):
        print(message)

    def user_prompt(self):
        print(self._ansi(self._USER_PROMPT, "You: "), end="", flush=True)

    def assistant_prompt(self, response: str):
        print(f"{self._ansi(self._ASSISTANT_PROMPT, 'Buzz: ')}{response}\n")

    def tool_call(self, text: str):
        print(f"  {self._ansi(self._TOOL_CALL, text)}")

    def tool_response(self, text: str):
        print(self._ansi(self._TOOL_RESPONSE, f"  ↳ {text}"))

    def removed(self, text: str) -> str:
        return self._ansi(self._REMOVED, text)

    def added(self, text: str) -> str:
        return self._ansi(self._ADDED, text)

    def error(self, message: str):
        print(self._ansi(self._ERROR, f"Error: {message}"))


display = TerminalDisplay()
