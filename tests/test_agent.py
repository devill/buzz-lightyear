import json
import pytest
from unittest.mock import Mock

from buzz.agent import Agent, AGENT_MD_PATH


@pytest.fixture
def mock_llm_client():
    mock = Mock()
    mock.return_value = "Hello! I'm Buzz Lightyear, ready to help!"
    return mock


@pytest.fixture
def expected_system_prompt():
    return AGENT_MD_PATH.read_text().strip()


class TestAgentInitialization:
    def test_initializes_with_system_prompt_in_history(self, mock_llm_client, expected_system_prompt):
        agent = Agent(llm_client=mock_llm_client)

        assert len(agent.messages) == 1
        assert agent.messages[0]["role"] == "system"
        assert agent.messages[0]["content"] == expected_system_prompt

    def test_accepts_custom_llm_client(self, mock_llm_client):
        agent = Agent(llm_client=mock_llm_client)
        agent.run("Hello!")
        mock_llm_client.assert_called()


class TestAgentRun:
    def test_adds_user_message_to_history(self, mock_llm_client):
        agent = Agent(llm_client=mock_llm_client)
        agent.run("What is Python?")

        user_messages = [m for m in agent.messages if m["role"] == "user"]
        assert len(user_messages) == 1
        assert user_messages[0]["content"] == "What is Python?"

    def test_adds_assistant_response_to_history(self, mock_llm_client):
        mock_llm_client.return_value = "Python is a programming language!"
        agent = Agent(llm_client=mock_llm_client)
        agent.run("What is Python?")

        assistant_messages = [m for m in agent.messages if m["role"] == "assistant"]
        assert len(assistant_messages) == 1
        assert assistant_messages[0]["content"] == "Python is a programming language!"

    def test_returns_assistant_response(self, mock_llm_client):
        mock_llm_client.return_value = "To infinity and beyond!"
        agent = Agent(llm_client=mock_llm_client)

        response = agent.run("Hello!")

        assert response == "To infinity and beyond!"

    def test_passes_full_history_to_llm(self, mock_llm_client):
        agent = Agent(llm_client=mock_llm_client)
        agent.run("Hello!")

        call_args = mock_llm_client.call_args[0][0]
        assert len(call_args) == 2
        assert call_args[0]["role"] == "system"
        assert call_args[1]["role"] == "user"
        assert call_args[1]["content"] == "Hello!"


class TestConversationContext:
    def test_maintains_context_across_turns(self, mock_llm_client):
        agent = Agent(llm_client=mock_llm_client)

        mock_llm_client.return_value = "First response"
        agent.run("First message")

        mock_llm_client.return_value = "Second response"
        agent.run("Second message")

        assert len(agent.messages) == 5
        assert agent.messages[0]["role"] == "system"
        assert agent.messages[1]["role"] == "user"
        assert agent.messages[1]["content"] == "First message"
        assert agent.messages[2]["role"] == "assistant"
        assert agent.messages[2]["content"] == "First response"
        assert agent.messages[3]["role"] == "user"
        assert agent.messages[3]["content"] == "Second message"
        assert agent.messages[4]["role"] == "assistant"
        assert agent.messages[4]["content"] == "Second response"

    def test_llm_receives_full_history_on_second_turn(self, mock_llm_client):
        agent = Agent(llm_client=mock_llm_client)

        mock_llm_client.return_value = "First response"
        agent.run("First message")

        mock_llm_client.return_value = "Second response"
        agent.run("Second message")

        second_call_args = mock_llm_client.call_args[0][0]
        assert len(second_call_args) == 4
        assert second_call_args[0]["role"] == "system"
        assert second_call_args[1]["role"] == "user"
        assert second_call_args[2]["role"] == "assistant"
        assert second_call_args[3]["role"] == "user"
        assert second_call_args[3]["content"] == "Second message"


class TestAgentResume:
    def test_resumes_session_from_file(self, mock_llm_client, tmp_path):
        sessions_dir = tmp_path / ".sessions"
        sessions_dir.mkdir()
        session_file = sessions_dir / "previous_session.jsonl"
        session_file.write_text(
            '{"role": "system", "content": "Be helpful"}\n'
            '{"role": "user", "content": "Hello"}\n'
            '{"role": "assistant", "content": "Hi there!"}\n'
        )

        agent = Agent(llm_client=mock_llm_client, resume_from=session_file)

        assert len(agent.messages) == 3
        assert agent.messages[0]["content"] == "Be helpful"
        assert agent.messages[1]["content"] == "Hello"
        assert agent.messages[2]["content"] == "Hi there!"

    def test_does_not_add_system_prompt_when_resuming(self, mock_llm_client, tmp_path, expected_system_prompt):
        sessions_dir = tmp_path / ".sessions"
        sessions_dir.mkdir()
        session_file = sessions_dir / "previous_session.jsonl"
        session_file.write_text('{"role": "system", "content": "Custom prompt"}\n')

        agent = Agent(llm_client=mock_llm_client, resume_from=session_file)

        system_messages = [m for m in agent.messages if m["role"] == "system"]
        assert len(system_messages) == 1
        assert system_messages[0]["content"] == "Custom prompt"
        assert system_messages[0]["content"] != expected_system_prompt

    def test_can_continue_conversation_after_resume(self, mock_llm_client, tmp_path):
        sessions_dir = tmp_path / ".sessions"
        sessions_dir.mkdir()
        session_file = sessions_dir / "previous_session.jsonl"
        session_file.write_text('{"role": "system", "content": "Be helpful"}\n')

        mock_llm_client.return_value = "New response"
        agent = Agent(llm_client=mock_llm_client, resume_from=session_file)
        response = agent.run("Continue please")

        assert response == "New response"
        assert len(agent.messages) == 3
        assert agent.messages[1]["content"] == "Continue please"
        assert agent.messages[2]["content"] == "New response"
