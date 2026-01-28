"""Tests for individual tools."""

import pytest

from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles
from buzz.tools.edit_file import EditFile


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


class TestEditFile:
    def test_replaces_text_in_existing_file(self, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        result, summary = EditFile.do(str(test_file), "World", "Python")

        assert test_file.read_text() == "Hello, Python!"

    def test_creates_file_if_not_exists(self, tmp_path):
        new_file = tmp_path / "new_file.txt"

        result, summary = EditFile.do(str(new_file), "", "New content")

        assert new_file.exists()
        assert new_file.read_text() == "New content"

    def test_returns_error_when_old_text_not_found(self, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        result, summary = EditFile.do(str(test_file), "Python", "Ruby")

        assert "Error" in result

    def test_replaces_first_occurrence_only(self, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello Hello Hello")

        EditFile.do(str(test_file), "Hello", "Hi")

        assert test_file.read_text() == "Hi Hello Hello"

    def test_creates_parent_directories(self, tmp_path):
        nested_file = tmp_path / "sub" / "dir" / "file.txt"

        EditFile.do(str(nested_file), "", "Content")

        assert nested_file.exists()
        assert nested_file.read_text() == "Content"

    def test_rejects_empty_old_text_on_existing_file(self, tmp_path):
        test_file = tmp_path / "existing.txt"
        test_file.write_text("Existing content")

        result, summary = EditFile.do(str(test_file), "", "New content")

        assert "Error" in result
        assert test_file.read_text() == "Existing content"


class TestToolRegistry:
    def test_all_tools_registered(self):
        from buzz.tools.registry import registry

        tool_names = [tool.__name__ for tool in registry.tools]
        assert "ReadFile" in tool_names
        assert "ListFiles" in tool_names
        assert "EditFile" in tool_names
        assert "RunCommand" in tool_names

    def test_get_returns_tool_class(self):
        from buzz.tools.registry import registry

        tool = registry.get("ReadFile")

        assert tool is not None
        assert tool.__name__ == "ReadFile"
        assert tool.description
        assert tool.parameters

    def test_get_returns_none_for_unknown(self):
        from buzz.tools.registry import registry

        tool = registry.get("nonexistent_tool")

        assert tool is None

    def test_execute_calls_do_method(self, tmp_path):
        from buzz.tools.registry import registry

        test_file = tmp_path / "test.txt"
        test_file.write_text("Test content")

        result, summary = registry.execute("ReadFile", {"path": str(test_file)})

        assert result == "Test content"

    def test_execute_handles_unknown_tool(self):
        from buzz.tools.registry import registry

        result, summary = registry.execute("fake_tool", {})

        assert "Error" in result
        assert "fake_tool" in result
