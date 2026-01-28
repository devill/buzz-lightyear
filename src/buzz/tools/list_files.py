from pathlib import Path


class ListFiles:
    description = "List contents of a directory"
    parameters = {
        "path": {
            "type": "string",
            "description": "Directory path (default: current directory)",
            "required": False,
        },
    }

    @staticmethod
    def do(path: str = ".") -> tuple[str, str]:
        try:
            dir_path = Path(path)
            if not dir_path.exists():
                error = f"Error: Directory not found: {path}"
                return error, error
            if not dir_path.is_dir():
                error = f"Error: Not a directory: {path}"
                return error, error

            entries = [
                f"{item.name}/" if item.is_dir() else item.name
                for item in sorted(dir_path.iterdir())
            ]

            if not entries:
                return "(empty directory)", "Listed 0 items"

            return "\n".join(entries), f"Listed {len(entries)} items"
        except Exception as e:
            error = f"Error listing directory: {e}"
            return error, error
