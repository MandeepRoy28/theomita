import typer 
from rich.console import Console 
from rich.panel import Panel
from pathlib import Path

from theomita.workspace import Workspace
from theomita.tools import ToolRegistry
from theomita.file_tools import read_file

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
        }
    )

    return registry

@app.command()
def workspace():
    """Display the Active Workspace"""
    registry = create_registry()

    console.print("[bold green]Workspace initialized![/bold green]")
    console.print(f"Current directory: {Path.cwd()}")
    console.print(f"Registered tools: {list(registry.tools.keys())}")



if __name__ == "__main__":
    app()

