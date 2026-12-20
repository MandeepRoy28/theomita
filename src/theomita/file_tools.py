from pathlib import Path
from theomita.workspace import Workspace

def read_file(workspace: Workspace, path : str) -> str:
    file_path = workspace.resolve(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    return file_path.read_text(encoding="utf-8")
    