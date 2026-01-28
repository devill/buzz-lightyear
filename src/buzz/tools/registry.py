from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles
from buzz.tools.edit_file import EditFile
from buzz.tools.run_command import RunCommand


class ToolRegistry:
    def __init__(self, tools=None):
        self.tools = tools if tools is not None else [ReadFile, ListFiles, EditFile, RunCommand]

    def format_for_prompt(self) -> str:
        lines = []

        for tool in self.tools:
            lines.append(f"- {tool.__name__}({self._format_params(tool)}): {tool.description}")
            for name, info in tool.parameters.items():
                lines.append(f"  - {name} ({info['type']}): {info['description']}")

        return "\n".join(lines)

    def _format_params(self, tool):
        return ", ".join([
            name if info.get("required") else f"{name}?"
            for name, info in tool.parameters.items()
        ])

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
