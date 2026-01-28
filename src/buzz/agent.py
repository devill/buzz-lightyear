import json
import re
from pathlib import Path

from buzz.llm import chat
from buzz.session import Session
from buzz.tools import registry
from buzz.display import TerminalDisplay, display as default_display

AGENT_MD_PATH = Path(__file__).parent.parent.parent / "AGENT.md"
MAX_TOOL_CALLS = 50


class Agent:
    def __init__(self, llm_client=None, display: TerminalDisplay = None, sessions_dir=None, resume_from=None):
        self.llm_client = llm_client if llm_client is not None else chat
        self.display = display if display is not None else default_display

        if resume_from:
            self._session = Session.load(resume_from, llm_client=self.llm_client)
        else:
            self._session = Session(llm_client=self.llm_client, sessions_dir=sessions_dir)
            self._session.system(self._build_system_prompt())

    def _build_system_prompt(self) -> str:
        base_prompt = AGENT_MD_PATH.read_text().strip()
        tools_section = f"Available tools:\n{registry.format_for_prompt()}"
        return f"{base_prompt}\n\n{tools_section}"

    def run(self, user_input: str) -> str:
        self._session.user(user_input)
        return self._run_tool_loop()

    def _run_tool_loop(self) -> str:
        for _ in range(MAX_TOOL_CALLS):
            response = self._call_llm()

            tool_calls = self._parse_tool_calls(response)

            if not tool_calls:
                return response

            for name, params in tool_calls:
                self._call_tool(name, params)

        self.display.error(f"Reached tool call limit ({MAX_TOOL_CALLS})")
        return ""

    def _parse_tool_calls(self, response):
        tool_calls = []
        for match in re.finditer(r'TOOL >> (\w+) (\{[^\n]*\})', response):
            try:
                tool_calls.append((match.group(1), json.loads(match.group(2))))
            except json.JSONDecodeError:
                pass
        return tool_calls

    def _call_tool(self, name, params):
        self.display.tool_call(f"{name}({params})")
        result, summary = registry.execute(name, params)
        self.display.tool_response(summary)
        self._session.user(f"Tool result:\n{result}")

    def _call_llm(self) -> str:
        response = self.llm_client(list(self._session.messages))
        self._session.assistant(response)

        return response

    @property
    def messages(self):
        return self._session.messages
