import difflib
from pathlib import Path
from theomita.workspace import Workspace

def read_file(workspace: Workspace, path : str) -> str:
    file_path = workspace.resolve(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    return file_path.read_text(encoding="utf-8")

def list_files(workspace: Workspace, path: str = ".") -> list[str]:
    directory = workspace.resolve(path)

    if not directory.is_dir():
        raise NotADirectoryError(f"Directory not found {directory}")

    ignored_dirs = {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        "node_modules",
        ".DS_Store"
    }

    files = []

    for item in directory.rglob("*"):
        if any(path in ignored_dirs for path in item.parts):
            continue

        if item.is_file():
            files.append(str(item.relative_to(workspace.root)))

    return sorted(files)

def write_file(workspace: Workspace, path: str, content: str) -> str:
    file_path = workspace.resolve(path)

    if file_path.parent.exists() is False:
        raise FileNotFoundError(
            f"Parent directory doesn't exist: {file_path.parent}"
        )

    file_path.write_text(content, encoding="utf-8")

    return f"File successfully written {path}"

def preview_write(workspace: Workspace, path: str, content: str) -> str:
    """Return the changes write_file will write without writting anything."""
    file_path = workspace.resolve(path)

    if file_path.is_file():
        current = file_path.read_text(encoding="utf-8")
        label = "current"
    else:
        current = ""
        label = "new_file"

    diff = difflib.unified_diff(
        current.splitlines(),
        content.splitlines(),
        fromfile=f"{path} ({label})",
        tofile=f"{path} (proposed)",
        lineterm=""
    )

    return "\n".join(diff) or "No visible changes."
