from pathlib import Path
from buzz.llm import chat
from buzz.session import Session

AGENT_MD_PATH = Path(__file__).parent.parent.parent / "AGENT.md"


class Agent:
    def __init__(self, llm_client=None, sessions_dir=None, resume_from=None):
        self.llm_client = llm_client if llm_client is not None else chat

        if resume_from:
            self._session = Session.load(resume_from, llm_client=self.llm_client)
        else:
            self._session = Session(llm_client=self.llm_client, sessions_dir=sessions_dir)
            self._session.system(AGENT_MD_PATH.read_text().strip())

    def run(self, user_input: str) -> str:
        self._session.user(user_input)

        response = self.llm_client(list(self._session.messages))
        self._session.assistant(response)

        return response

    @property
    def messages(self):
        return self._session.messages
