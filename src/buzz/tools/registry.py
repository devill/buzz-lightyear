from buzz.tools.read_file import ReadFile
from buzz.tools.list_files import ListFiles
from buzz.tools.edit_file import EditFile


class ToolRegistry:
    def __init__(self, tools=None):
        self.tools = tools if tools is not None else [ReadFile, ListFiles, EditFile]

    def format_for_prompt(self) -> str:
        lines = []
        for tool in self.tools:
            param_names = [
                name if info.get("required") else f"{name}?"
                for name, info in tool.parameters.items()
            ]
            params_str = ", ".join(param_names)
            lines.append(f"- {tool.__name__}({params_str}): {tool.description}")
            for name, info in tool.parameters.items():
                lines.append(f"  - {name} ({info['type']}): {info['description']}")
        return "\n".join(lines)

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
