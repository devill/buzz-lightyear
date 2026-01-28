from pathlib import Path
from buzz.llm import chat
from buzz.session import Session

AGENT_MD_PATH = Path(__file__).parent.parent.parent / "AGENT.md"


class Agent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client if llm_client is not None else chat

        self._session = Session(llm_client=self.llm_client)
        self._session.system(AGENT_MD_PATH.read_text().strip())

    @property
    def messages(self):
        return self._session.messages

    def run(self, user_input: str) -> str:
        self._session.user(user_input)

        response = self.llm_client(list(self._session.messages))
        self._session.assistant(response)

        return response
