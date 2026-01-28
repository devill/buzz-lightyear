"""Tests for individual tools."""

import pytest

from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles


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


class TestListFiles:
    def test_lists_files_in_directory(self, tmp_path):
        (tmp_path / "file1.txt").write_text("content")
        (tmp_path / "file2.py").write_text("content")

        content, summary = ListFiles.do(str(tmp_path))

        assert "file1.txt" in content
        assert "file2.py" in content
        assert "2 items" in summary

    def test_marks_directories_with_slash(self, tmp_path):
        (tmp_path / "subdir").mkdir()
        (tmp_path / "file.txt").write_text("content")

        content, summary = ListFiles.do(str(tmp_path))

        assert "subdir/" in content
        assert "file.txt" in content
        assert "file.txt/" not in content

    def test_defaults_to_current_directory(self, tmp_path, monkeypatch):
        (tmp_path / "test.txt").write_text("content")
        monkeypatch.chdir(tmp_path)

        content, summary = ListFiles.do()

        assert "test.txt" in content

    def test_returns_error_for_nonexistent_directory(self, tmp_path):
        nonexistent = tmp_path / "does_not_exist"

        content, summary = ListFiles.do(str(nonexistent))

        assert "Error" in content
        assert content == summary

    def test_handles_empty_directory(self, tmp_path):
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        content, summary = ListFiles.do(str(empty_dir))

        assert "empty" in content.lower()
        assert "0 items" in summary
