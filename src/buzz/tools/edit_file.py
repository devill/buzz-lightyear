from pathlib import Path

from buzz.display import display


class EditFile:
    description = "Replace old_text with new_text in a file (creates file if old_text is empty)"
    parameters = {
        "path": {
            "type": "string",
            "description": "Path to the file to edit",
            "required": True,
        },
        "old_text": {
            "type": "string",
            "description": "Text to find and replace (empty string to create new file)",
            "required": True,
        },
        "new_text": {
            "type": "string",
            "description": "Text to replace old_text with",
            "required": True,
        },
    }

    @staticmethod
    def do(path: str, old_text: str, new_text: str) -> tuple[str, str]:
        file_path = Path(path)

        try:
            if not file_path.exists():
                if old_text == "":
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    file_path.write_text(new_text)
                    return f"Created {path}", f"Created {path}"
                else:
                    error = f"Error: File not found: {path}"
                    return error, error

            content = file_path.read_text()

            if old_text == "":
                error = f"Error: old_text cannot be empty for existing file"
                return error, error

            if old_text not in content:
                error = f"Error: Text not found in file"
                return error, error

            new_content = content.replace(old_text, new_text, 1)
            file_path.write_text(new_content)

            return f"Updated {path}", _format_diff(old_text, new_text)
        except Exception as e:
            error = f"Error editing file: {e}"
            return error, error


def _format_diff(old_text: str, new_text: str) -> str:
    old_display = _truncate(old_text, 30) if old_text else "(empty)"
    new_display = _truncate(new_text, 30) if new_text else "(empty)"
    return f"{display.removed(old_display)} → {display.added(new_display)}"


def _truncate(text: str, max_length: int) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
