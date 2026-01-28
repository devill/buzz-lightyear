"""Tests for agent with tool calling."""

import pytest
from unittest.mock import Mock

from buzz.agent import Agent


@pytest.fixture
def mock_display():
    """Mock display that captures calls."""
    display = Mock()
    return display


class TestAgentDetectsToolCalls:
    """Tests for agent detecting and parsing tool calls."""

    def test_detects_tool_call_in_response(self, tmp_path, mock_display):
        """Agent should detect when LLM response contains a tool call."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> ReadFile {{"path": "{test_file}"}}',
            "The file contains: Hello, World!"
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        result = agent.run("Read the test file")

        assert mock_llm.call_count == 3
        assert "Hello, World!" in result

    def test_returns_response_when_no_tool_call(self, mock_display):
        """Agent should return response directly when no tool call present."""
        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            "I can help you with that! What would you like to do?"
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        result = agent.run("Hello!")

        assert mock_llm.call_count == 2
        assert result == "I can help you with that! What would you like to do?"


class TestAgentExecutesTools:
    """Tests for agent executing tools."""

    def test_executes_read_file_tool(self, tmp_path, mock_display):
        """Agent should execute read_file and send result back to LLM."""
        test_file = tmp_path / "readme.txt"
        test_file.write_text("This is the readme content.")

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> ReadFile {{"path": "{test_file}"}}',
            "The file says: This is the readme content."
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("Read readme.txt")

        # Check that third call includes tool result (skip summary call)
        third_call_messages = mock_llm.call_args_list[2][0][0]
        tool_result_message = third_call_messages[-1]
        assert tool_result_message["role"] == "user"
        assert "This is the readme content." in tool_result_message["content"]

    def test_displays_tool_call_and_response(self, tmp_path, mock_display):
        """Agent should display tool call and response."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> ReadFile {{"path": "{test_file}"}}',
            "Done"
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("Read the file")

        mock_display.tool_call.assert_called_once()
        mock_display.tool_response.assert_called_once()

    def test_executes_list_files_tool(self, tmp_path, mock_display):
        (tmp_path / "file1.py").write_text("content")
        (tmp_path / "file2.txt").write_text("content")
        (tmp_path / "subdir").mkdir()

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> ListFiles {{"path": "{tmp_path}"}}',
            "I found 2 files and 1 directory."
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("List the files")

        third_call_messages = mock_llm.call_args_list[2][0][0]
        tool_result = third_call_messages[-1]["content"]
        assert "file1.py" in tool_result
        assert "file2.txt" in tool_result
        assert "subdir/" in tool_result

    def test_executes_edit_file_tool(self, tmp_path, mock_display):
        test_file = tmp_path / "code.py"
        test_file.write_text('print("hello")')

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> EditFile {{"path": "{test_file}", "old_text": "hello", "new_text": "world"}}',
            "I've updated the file."
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("Change hello to world")

        assert test_file.read_text() == 'print("world")'


class TestAgentToolErrorHandling:
    """Tests for agent handling tool errors."""

    def test_handles_tool_error_gracefully(self, tmp_path, mock_display):
        """Agent should handle tool errors and let LLM respond."""
        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            'TOOL >> ReadFile {"path": "/nonexistent/file.txt"}',
            "I couldn't read that file because it doesn't exist."
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        result = agent.run("Read /nonexistent/file.txt")

        # Third call should include error message
        third_call_messages = mock_llm.call_args_list[2][0][0]
        tool_result = third_call_messages[-1]["content"]
        assert "Error" in tool_result

    def test_handles_unknown_tool(self, mock_display):
        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            'TOOL >> UnknownTool {"param": "value"}',
            "Sorry, I tried to use a tool that doesn't exist."
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("Do something")

        third_call_messages = mock_llm.call_args_list[2][0][0]
        tool_result = third_call_messages[-1]["content"]
        assert "Error" in tool_result
        assert "UnknownTool" in tool_result


class TestAgentToolLoopLimit:
    """Tests for preventing infinite tool loops."""

    def test_limits_consecutive_tool_calls(self, mock_display):
        """Agent should stop after max consecutive tool calls."""
        mock_llm = Mock()
        # First call is summary, rest are tool calls
        mock_llm.side_effect = ["session_summary"] + ['TOOL >> ReadFile {"path": "somefile.txt"}'] * 51

        agent = Agent(llm_client=mock_llm, display=mock_display)
        result = agent.run("List all the things")

        # 1 summary + 50 tool loop calls
        assert mock_llm.call_count == 51
        assert result == ""
        mock_display.error.assert_called_once()


class TestAgentMessageHistory:
    """Tests for correct message history with tools."""

    def test_tool_results_added_to_history(self, tmp_path, mock_display):
        """Tool results should be properly added to conversation history."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        mock_llm = Mock()
        mock_llm.side_effect = [
            "session_summary",  # Session summary generation
            f'TOOL >> ReadFile {{"path": "{test_file}"}}',
            "The file content is: content"
        ]

        agent = Agent(llm_client=mock_llm, display=mock_display)
        agent.run("Read the file")

        # History should include: system, user, assistant (tool call), user (tool result), assistant (final)
        assert len(agent.messages) == 5
        assert agent.messages[2]["role"] == "assistant"  # tool call
        assert agent.messages[3]["role"] == "user"  # tool result
        assert agent.messages[4]["role"] == "assistant"  # final response
