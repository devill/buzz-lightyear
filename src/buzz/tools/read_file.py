from pathlib import Path


class ReadFile:
    description = "Read contents of a file"
    parameters = {
        "path": {
            "type": "string",
            "description": "Path to the file to read",
            "required": True,
        },
    }

    @staticmethod
    def do(path: str) -> tuple[str, str]:
        try:
            content = Path(path).read_text()
            line_count = len(content.split("\n"))
            return content, f"Read {line_count} lines from {path}"
        except FileNotFoundError:
            error = f"Error: File not found: {path}"
            return error, error
        except Exception as e:
            error = f"Error reading file: {e}"
            return error, error
