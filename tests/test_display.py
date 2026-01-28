import pytest
from buzz.display import TerminalDisplay


@pytest.fixture
def display():
    return TerminalDisplay()


class TestTerminalDisplay:
    def test_system_prints_message(self, display, capsys):
        display.system("hello world")
        out = capsys.readouterr().out
        assert out == "hello world\n"

    def test_user_prompt_has_ansi_codes(self, display, capsys):
        display.user_prompt()
        out = capsys.readouterr().out
        assert "\033[" in out
        assert "You:" in out

    def test_assistant_prompt_has_ansi_codes(self, display, capsys):
        display.assistant_prompt("test response")
        out = capsys.readouterr().out
        assert "\033[" in out
        assert "Buzz:" in out
        assert "test response" in out

    def test_tool_call_has_ansi_codes(self, display, capsys):
        display.tool_call("ReadFile test.txt")
        out = capsys.readouterr().out
        assert "\033[" in out
        assert "ReadFile test.txt" in out

    def test_tool_response_has_ansi_codes(self, display, capsys):
        display.tool_response("file contents here")
        out = capsys.readouterr().out
        assert "\033[" in out
        assert "file contents here" in out

    def test_error_has_ansi_codes(self, display, capsys):
        display.error("something went wrong")
        out = capsys.readouterr().out
        assert "\033[" in out
        assert "Error:" in out
        assert "something went wrong" in out

    def test_removed_returns_colored_string(self, display):
        result = display.removed("deleted text")
        assert "\033[" in result
        assert "deleted text" in result

    def test_added_returns_colored_string(self, display):
        result = display.added("new text")
        assert "\033[" in result
        assert "new text" in result
