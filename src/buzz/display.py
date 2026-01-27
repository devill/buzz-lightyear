"""Terminal display with semantic ANSI colors.

All terminal output goes through this module - no print() calls elsewhere.
"""


class TerminalDisplay:
    _RESET = "\033[0m"
    _USER_PROMPT = 95
    _ASSISTANT_PROMPT = 96
    _ERROR = 91

    def _ansi(self, code: int, text: str) -> str:
        return f"\033[{code}m{text}{self._RESET}"

    def system(self, message: str):
        print(message)

    def user_prompt(self):
        print(self._ansi(self._USER_PROMPT, "You: "), end="", flush=True)

    def assistant_prompt(self, response: str):
        print(f"{self._ansi(self._ASSISTANT_PROMPT, 'Buzz: ')}{response}\n")

    def error(self, message: str):
        print(self._ansi(self._ERROR,f"Error: {message}"))


display = TerminalDisplay()
