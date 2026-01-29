import inspect

from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles
from buzz.tools.edit_file import EditFile
from buzz.tools.run_command import RunCommand

TYPE_NAMES = {str: "string", int: "integer", bool: "boolean", float: "number"}


class ToolRegistry:
    def __init__(self, tools=None):
        self.tools = tools if tools is not None else [ReadFile, ListFiles, EditFile, RunCommand]

    def format_for_prompt(self) -> str:
        return "\n".join(self._tool_descriptor(tool) for tool in self.tools)

    def _tool_descriptor(self, tool) -> str:
        return "\n".join([(self._tool_header(tool))] + self._tool_parameters(tool))

    def _tool_parameters(self, tool):
        return [f"  - {name} ({p['type']}): {p['description']}" for name, p in self._get_params(tool).items()]

    def _tool_header(self, tool) -> str:
        return f"- {tool.__name__}({self._tool_signature(tool)}): {tool.__doc__}"

    def _tool_signature(self, tool):
        return ", ".join(
            name if p["required"] else f"{name}?"
            for name, p in self._get_params(tool).items()
        )

    def _get_params(self, tool) -> dict:
        return {
            name: {
                "type": TYPE_NAMES.get(param.annotation, "string"),
                "description": self._parse_docstring(tool.do.__doc__ or "").get(name, ""),
                "required": param.default is inspect.Parameter.empty,
            }
            for name, param in inspect.signature(tool.do).parameters.items()
        }

    def _parse_docstring(self, docstring: str) -> dict:
        pairs = [line.split(":", 1) for line in docstring.strip().split("\n") if ":" in line]
        return {name.strip(): desc.strip() for name, desc in pairs}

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
