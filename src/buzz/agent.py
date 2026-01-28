from pathlib import Path
from buzz.llm import chat

AGENT_MD_PATH = Path(__file__).parent.parent.parent / "AGENT.md"


class Agent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client if llm_client is not None else chat

        system_prompt = AGENT_MD_PATH.read_text().strip()
        self.messages = [{"role": "system", "content": system_prompt}]

    def run(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})

        response = self.llm_client(list(self.messages))
        self.messages.append({"role": "assistant", "content": response})

        return response
