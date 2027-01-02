from typing import Callable, Any
from jsonschema import validate

class ToolRegistry:
    def __init__(self):
        self.tools: dict[str, dict] = {}

    def register(self, name: str, func: Callable, description: str, parameters: dict, requires_approval: bool = False, preview: Callable | None = None):
        self.tools[name] = {
            "function": func,
            "description": description,
            "parameters": parameters,
            "requires_approval": requires_approval,
            "preview": preview
        }

    def execute(self, name: str, **kwargs) -> Any:
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' is not registered.")

        tool = self.tools[name]

        validate(
            instance=kwargs,
            schema=tool["parameters"]
        )

        # Required approval for file modifications
        if tool["requires_approval"]:
            path = kwargs.get("path", "Unknown")

            print("\nFile modification requested:")
            print(f"Tool: {name}")
            print(f"File: {path}")

            if tool["preview"]:
                print("\n---Proposed Changes---")
                print(tool["preview"](**kwargs))

            approval = input(
                "Allow this operation? (yes/no): "
            ).strip().lower()

            if approval != "yes": 
                return "Operation cancelled by user."

        function = tool["function"]  
        return function(**kwargs)

    def get_definitions(self) -> list[dict]:
        definitions = []

        for name, tool in self.tools.items():
            definitions.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": tool["description"],
                    "parameters": tool["parameters"]
                },
            })

        return definitions