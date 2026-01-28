import json
import pytest
from unittest.mock import Mock, patch
from pathlib import Path

from buzz.session import Session


@pytest.fixture
def mock_llm_client():
    mock = Mock()
    mock.return_value = "fix_bug"
    return mock


@pytest.fixture
def sessions_dir(tmp_path):
    return tmp_path / ".sessions"


class TestSessionMessageStorage:
    def test_initializes_with_empty_messages(self, mock_llm_client):
        session = Session(llm_client=mock_llm_client)

        assert session.messages == []

    def test_stores_message_when_added(self, mock_llm_client, sessions_dir):
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.user("Hello")

        assert len(session.messages) == 1
        assert session.messages[0] == {"role": "user", "content": "Hello"}


class TestSessionPersistence:
    def test_creates_sessions_directory_on_first_user_message(self, mock_llm_client, sessions_dir):
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.system("System prompt")
        assert not sessions_dir.exists()

        session.user("Fix the bug")
        assert sessions_dir.exists()

    def test_creates_session_file_on_first_user_message(self, mock_llm_client, sessions_dir):
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.user("Fix the bug")

        files = list(sessions_dir.glob("*.jsonl"))
        assert len(files) == 1

    @patch("buzz.session.datetime")
    def test_session_filename_has_correct_format(self, mock_datetime, mock_llm_client, sessions_dir):
        mock_datetime.now.return_value.strftime.return_value = "20250128_143022"
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.user("Fix the login bug")

        files = list(sessions_dir.glob("*.jsonl"))
        assert len(files) == 1
        assert files[0].name == "20250128_143022_fix_bug.jsonl"

    def test_writes_messages_to_jsonl_file(self, mock_llm_client, sessions_dir):
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.user("Hello")

        files = list(sessions_dir.glob("*.jsonl"))
        lines = files[0].read_text().strip().split("\n")
        assert len(lines) == 1
        assert json.loads(lines[0]) == {"role": "user", "content": "Hello"}

    def test_appends_each_message_to_file(self, mock_llm_client, sessions_dir):
        session = Session(llm_client=mock_llm_client, sessions_dir=sessions_dir)

        session.user("Hello")
        session.assistant("Hi there!")

        files = list(sessions_dir.glob("*.jsonl"))
        lines = files[0].read_text().strip().split("\n")
        assert len(lines) == 2
        assert json.loads(lines[0]) == {"role": "user", "content": "Hello"}
        assert json.loads(lines[1]) == {"role": "assistant", "content": "Hi there!"}
