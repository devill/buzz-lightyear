import inspect

from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles

TYPE_NAMES = {str: "string", int: "integer", bool: "boolean", float: "number"}


class ToolRegistry:
    def __init__(self, tools=None):
        self.tools = tools if tools is not None else [ReadFile, ListFiles]

    def format_for_prompt(self) -> str:
        lines = []
        for tool in self.tools:
            params = self._get_params(tool)
            param_str = ", ".join(
                name if p["required"] else f"{name}?"
                for name, p in params.items()
            )
            lines.append(f"- {tool.__name__}({param_str}): {tool.__doc__}")
            for name, p in params.items():
                lines.append(f"  - {name} ({p['type']}): {p['description']}")
        return "\n".join(lines)

    def _get_params(self, tool) -> dict:
        sig = inspect.signature(tool.do)
        descriptions = self._parse_docstring(tool.do.__doc__ or "")
        params = {}
        for name, param in sig.parameters.items():
            type_hint = param.annotation
            params[name] = {
                "type": TYPE_NAMES.get(type_hint, "string"),
                "description": descriptions.get(name, ""),
                "required": param.default is inspect.Parameter.empty,
            }
        return params

    def _parse_docstring(self, docstring: str) -> dict:
        descriptions = {}
        for line in docstring.strip().split("\n"):
            if ":" in line:
                name, desc = line.split(":", 1)
                descriptions[name.strip()] = desc.strip()
        return descriptions

    def get(self, name: str):
        for tool in self.tools:
            if tool.__name__ == name:
                return tool
        return None

    def execute(self, name: str, params: dict) -> tuple[str, str]:
        tool = self.get(name)
        if not tool:
            error = f"Error: Unknown tool '{name}'"
            return error, error
        return tool.do(**params)


registry = ToolRegistry()
