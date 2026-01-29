from pathlib import Path


class ReadFile:
    """Read contents of a file"""

    @staticmethod
    def do(path: str) -> tuple[str, str]:
        """path: Path to the file to read"""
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
