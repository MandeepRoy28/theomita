from pathlib import Path

class Workspace:
    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()

        if not self.root.is_dir():
            raise NotADirectoryError(
                f"Workspace does not exist or is not a directory: {self.root}"
            )

    def resolve(self, path: str) -> Path:
        target = (self.root / path).expanduser().resolve()

        if not target.is_relative_to(self.root):
            raise PermissionError(
                f"Access outside workspace is not allowed"
            )

        return target

        

    