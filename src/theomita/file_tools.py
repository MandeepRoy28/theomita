import difflib
import shutil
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
        ".DS_Store",
        ".theomita"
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

    backup_file(workspace, path)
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

def get_backups(workspace: Workspace, path: str) -> list[Path]:
    """Returns the backups of a file. Oldest first."""
    relative_path = workspace.resolve(path).relative_to(workspace.root)
    folder = workspace.root / ".theomita" / "backups" / relative_path

    return sorted(folder.glob("*.bak"))

def backup_file(workspace: Workspace, path: str) -> None:
    """Save a copy of the file before it changes"""
    file_path = workspace.resolve(path)

    # A new file has nothing it backup
    if not file_path.is_file():
        return 

    backups = get_backups(workspace, path)
    number = int(backups[-1].stem) + 1 if backups else 1

    relative_path = file_path.relative_to(workspace.root)
    folder = workspace.root / ".theomita" / "backups" / relative_path
    folder.mkdir(parents=True, exist_ok=True)

    shutil.copy2(file_path, folder/ f"{number:04d}.bak")

def latest_backup(workspace: Workspace, path: str) -> Path:
    """Get the latest Backup"""
    backups = get_backups(workspace, path)

    if not backups:
        raise FileNotFoundError(f"No backup files for {path}")

    return backups[-1]

def preview_undo(workspace: Workspace, path: str) -> str:
    """Return the changes undo will do."""
    backup = latest_backup(workspace, path)
    return preview_write(workspace, path, backup.read_text(encoding="utf-8"))

def undo_write(workspace: Workspace, path: str) -> str:
    """Put back the version of a file from before its last change."""
    backup = latest_backup(workspace, path)

    shutil.copy2(backup, workspace.resolve(path))
    backup.unlink()

    return f"Restored the previous version of {path}"