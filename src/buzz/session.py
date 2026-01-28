import json
import re
from datetime import datetime
from pathlib import Path


class Session:
    def __init__(self, llm_client, sessions_dir=None):
        self._llm_client = llm_client
        self._messages = []
        self._sessions_dir = Path(sessions_dir) if sessions_dir else None
        self._session_file = None

    @property
    def messages(self):
        return self._messages

    def system(self, content):
        self._add_message({"role": "system", "content": content})

    def user(self, content):
        self._add_message({"role": "user", "content": content})

    def assistant(self, content):
        self._add_message({"role": "assistant", "content": content})

    def _add_message(self, message: dict):
        self._messages.append(message)

        if self._sessions_dir is None:
            return

        if message["role"] == "user" and self._session_file is None:
            self._create_session_file(message["content"])

        if self._session_file:
            self._persist_message(message)

    def _create_session_file(self, user_content: str):
        self._sessions_dir.mkdir(parents=True, exist_ok=True)

        summary = self._generate_summary(user_content)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{summary}.jsonl"

        self._session_file = self._sessions_dir / filename

        for msg in self._messages[:-1]:
            self._persist_message(msg)

    def _generate_summary(self, content: str) -> str:
        prompt = [
            {"role": "system", "content": "Summarize the user request in max 3 words, lowercase, no punctuation. Reply with ONLY the summary, nothing else."},
            {"role": "user", "content": content}
        ]
        summary = self._llm_client(prompt)
        return self._sanitize_filename(summary)

    def _sanitize_filename(self, text: str) -> str:
        sanitized = re.sub(r'[^\w\s-]', '', text.lower())
        sanitized = re.sub(r'\s+', '_', sanitized.strip())
        return sanitized[:50]

    def _persist_message(self, message: dict):
        with open(self._session_file, "a") as f:
            f.write(json.dumps(message) + "\n")

    @classmethod
    def load(cls, filepath, llm_client):
        filepath = Path(filepath)
        session = cls(llm_client=llm_client, sessions_dir=filepath.parent)
        session._session_file = filepath

        with open(filepath) as f:
            for line in f:
                if line.strip():
                    session._messages.append(json.loads(line))

        return session
