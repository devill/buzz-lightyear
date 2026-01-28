"""Tests for RunCommand tool with consent."""

import pytest
from unittest.mock import patch


class TestRunCommand:
    def test_asks_for_consent_before_running(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=True) as mock_consent:
            RunCommand.do("echo hello")

        mock_consent.assert_called_once()
        assert "echo hello" in mock_consent.call_args[0][0]

    def test_runs_command_when_consent_given(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=True):
            result, summary = RunCommand.do("echo hello")

        assert "hello" in result

    def test_returns_denial_message_when_consent_refused(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=False):
            result, summary = RunCommand.do("echo hello")

        assert "denied" in result.lower() or "refused" in result.lower()

    def test_captures_command_output(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=True):
            result, summary = RunCommand.do("echo 'line1' && echo 'line2'")

        assert "line1" in result
        assert "line2" in result

    def test_returns_error_for_failed_command(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=True):
            result, summary = RunCommand.do("exit 1")

        assert "error" in result.lower() or "failed" in result.lower()

    def test_captures_stderr(self):
        from buzz.tools.run_command import RunCommand

        with patch("buzz.tools.run_command.ask_consent", return_value=True):
            result, summary = RunCommand.do("echo error >&2")

        assert "error" in result

    def test_has_required_class_attributes(self):
        from buzz.tools.run_command import RunCommand

        assert hasattr(RunCommand, "description")
        assert hasattr(RunCommand, "parameters")
        assert "command" in RunCommand.parameters


class TestConsent:
    def test_returns_true_for_y(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value="y"):
            assert ask_consent("Run?") is True

    def test_returns_true_for_Y(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value="Y"):
            assert ask_consent("Run?") is True

    def test_returns_false_for_n(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value="n"):
            assert ask_consent("Run?") is False

    def test_returns_false_for_empty(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value=""):
            assert ask_consent("Run?") is False

    def test_returns_false_for_random_input(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value="maybe"):
            assert ask_consent("Run?") is False

    def test_prompt_includes_message(self):
        from buzz.consent import ask_consent

        with patch("builtins.input", return_value="n") as mock_input:
            ask_consent("Execute rm -rf?")

        assert "Execute rm -rf?" in mock_input.call_args[0][0]
