import typer 
from rich.console import Console 
from rich.panel import Panel
from pathlib import Path

from theomita.workspace import Workspace
from theomita.tools import ToolRegistry
from theomita.file_tools import read_file, list_files, write_file, preview_write, undo_write, preview_undo
from theomita.code_tools import validate_code, repair_code

from theomita.agent import Agent
from theomita.llm import LocalLLM

app = typer.Typer(
    name="theomita",
    help="Theomita - Your Local Coding Agent",
    no_args_is_help=True
)

console = Console()


@app.command()
def hello():
    """Start Theomita"""
    console.print(
        Panel(
            "[bold cyan]Welcome to Theomita![/bold cyan]\n"
            "Your local coding agent is here.",
            title="Theomita v0.1"
        )
    )

@app.command()
def version():
    """Display Theomita Version"""
    console.print("Theomita v0.1.0")

@app.command()
def workspace():
    """Display the Active Workspace"""
    registry = create_registry()

    console.print("[bold green]Workspace initialized![/bold green]")
    console.print(f"Current directory: {Path.cwd()}")
    console.print(f"Registered tools: {list(registry.tools.keys())}")

@app.command()
def test_agent():
    agent = create_agent()

    console.print("[green]Agent initialized successfully![/green]")
    console.print(f"Registered tools: {list(agent.tool_registry.tools.keys())}")

@app.command()
def chat():
    """Start and Interractive Chat with """
    agent = create_agent()
    print("Welcome to Theomita!")
    print("Type 'exit' for quit.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("GoodBye!")
            break

        if not user_input:
            continue

        response = agent.run(user_input)
        print(f"\nTheomita: {response}\n")

def create_registry() -> ToolRegistry: 
    workspace = Workspace(Path.cwd())

    registry = ToolRegistry()
    registry.register(
        name="read_file",
        func=lambda path: read_file(workspace, path),
        description="Read a file from the current workspace.",
        parameters={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to read."
                }
            },
            "required": ["path"]
        },
        requires_approval=False
    )

    registry.register(
        name="list_files",
        func=lambda path=".": list_files(workspace, path),
        description="Lists files recursively inside a directory in the current workspace",
        parameters={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Directory path to list. Defaults to the workspace root."
                }
            },
            "required": []
        },
        requires_approval=False
    )

    registry.register(
        name="write_file",
        func=lambda path, content: write_file(workspace, path, content),
        description="Create and Update a file inside the current working workspace.",
        parameters={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path of the file to create or update."
                },
                "content": {
                    "type": "string",
                    "description": "The content to write in the path."
                }
            },
            "required": ["path", "content"]
        },
        requires_approval=True,
        preview=lambda path, content: preview_write(workspace, path, content)
    )

    registry.register(
        name="validate_code",
        func=lambda path, language: validate_code(workspace, path, language),
        description="Validate source code for syntax errors.",
        parameters={
            "type": "object",
            "properties":{
                "path": {
                    "type": "string",
                    "description": "Path of the source file"
                },
                "language":{
                    "type": "string",
                    "description": "Programming Language, currently python"
                }
            },
            "required": ["path", "language"]
        },
        requires_approval=False
    )

    registry.register(
        name="undo_write",
        func=lambda path: undo_write(workspace, path),
        description="Undo the last change of a file by restoring the previous version.",
        parameters={
            "type": "object",
            "properties":{
                "path":{
                    "type": "string",
                    "description": "The path of a file to restore."
                }
            },
            "required": ["path"]
        },
        requires_approval=True,
        preview=lambda path: preview_undo(workspace, path)
    )

    return registry

def create_agent() -> Agent:
    registry = create_registry()

    llm = LocalLLM(model_name="mlx-community/Qwen3-14B-4bit")

    registry.register(
        name="repair_code",
        func=lambda path, language: repair_code(llm, registry, path, language),
        description="Repair syntax errors in a source file. Generates a fix, asks the user for approval, saves it and validates it.",
        parameters={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path of the source file to repair"
                },
                "language": {
                    "type": "string",
                    "description": "Programming language, currently python"
                }
            },
            "required": ["path", "language"]
        },
        requires_approval=False ## This is LLM depended tool, so we need to pass it with LLM, that's why it's inside create_agent.
    )

    agent = Agent(
        llm=llm,
        tool_registry=registry
    )

    return agent

if __name__ == "__main__":
    app()

