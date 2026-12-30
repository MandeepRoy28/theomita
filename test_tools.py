# from pathlib import Path

# from theomita.tools import ToolRegistry
# from theomita.file_tools import read_file
# from theomita.workspace import Workspace

# workspace = Workspace(Path.cwd())

# registry = ToolRegistry()
# registry.register("read_file", lambda path: read_file(workspace, path))

# result = registry.execute("read_file", path="README.md")
# print(result)

from theomita.workspace import Workspace
from theomita.file_tools import list_files

workspace = Workspace(".")

files = list_files(workspace, ".")

for file in files:
    print(file)
