from typing import Callable, Any
from jsonschema import validate

class ToolRegistry:
    def __init__(self):
        self.tools: dict[str, dict] = {}

    def register(self, name: str, func: Callable, description: str, parameters: dict):
        self.tools[name] = {
            "function": func,
            "description": description,
            "parameters": parameters
        }

    def execute(self, name: str, **kwargs) -> Any:
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' is not registered.")

        tool = self.tools[name]

        validate(
            instance=kwargs,
            schema=tool["parameters"]
        )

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