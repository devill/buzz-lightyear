"""Tests for individual tools."""

import pytest

from buzz.tools.read_file import ReadFile


class TestReadFile:
    def test_reads_existing_file(self, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        content, summary = ReadFile.do(str(test_file))

        assert content == "Hello, World!"
        assert "1 lines" in summary

    def test_returns_error_for_nonexistent_file(self, tmp_path):
        nonexistent = tmp_path / "does_not_exist.txt"

        content, summary = ReadFile.do(str(nonexistent))

        assert "Error" in content
        assert "does_not_exist.txt" in content
        assert content == summary

    def test_reads_file_with_multiple_lines(self, tmp_path):
        test_file = tmp_path / "multiline.txt"
        test_file.write_text("Line 1\nLine 2\nLine 3")

        content, summary = ReadFile.do(str(test_file))

        assert content == "Line 1\nLine 2\nLine 3"
        assert "3 lines" in summary

    def test_reads_empty_file(self, tmp_path):
        test_file = tmp_path / "empty.txt"
        test_file.write_text("")

        content, summary = ReadFile.do(str(test_file))

        assert content == ""
        assert "1 lines" in summary
