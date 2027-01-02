# Theomita

> **Education should be free for everyone, and everyone should have an equal opportunity to learn.**

A small coding agent that runs on your own Mac, built from scratch in Python so you can read it, understand it and learn from it.

There is no agent framework here. The agent loop, the tool system and the safety checks are all plain Python in one small folder.

> **Status:** early version (v0.1.0), in active development.

## Demo

`invalid.py` has a missing bracket. Ask Theomita to fix it:

```text
You: fix invalid.py

---Validation Failed---
SyntaxError: '(' was never closed (<source>, line 1)

---Attempt 1 of 3
print("Hello World")

---Proposed Changes----
--- invalid.py (current)
+++ invalid.py (proposed)
@@ -1 +1 @@
-print("Hello World"
+print("Hello World")

File modification requested:
Tool: write_file
File: invalid.py
Allow this operation? (yes/no): yes

Theomita: The file `invalid.py` has been successfully repaired and now passes validation.
```

Answer `no` and the file stays exactly as it was.

## What it can do

- Chat with a language model running locally on your machine
- List, read and write files in the folder you start it from
- Check Python files for syntax errors
- Repair syntax errors: generate a fix, check it, and retry up to 3 times using the error from the last attempt
- Ask for your approval before writing any file
- Summarize older messages when a conversation gets long

## Requirements

- A Mac with Apple Silicon (the model runs on [MLX](https://github.com/ml-explore/mlx))
- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- About 8 GB of free disk space for the model

Developed on a MacBook Air M5 with 24 GB of memory. It has not been tested on smaller machines yet. Support for computers with less memory, and for Windows and Linux, is planned.

## Install and run

```bash
git clone https://github.com/MandeepRoy28/theomita.git
cd theomita
uv sync
uv run theomita chat
```

The first run downloads the model, [Qwen3-14B (4-bit)](https://huggingface.co/mlx-community/Qwen3-14B-4bit), so it takes a while. After that, the model runs locally.

Then try:

```text
Is invalid.py valid?
fix invalid.py
exit
```

## How it works

```text
You
 |
 v
Agent.run()  <-------------------+
 |                               |
 v                               |
Local LLM                        |
 |                               |
 +-- plain answer --> You        |
 |                               |
 +-- tool call                   |
       |                         |
       v                         |
     ToolRegistry.execute()      |
       |  checks the arguments   |
       |  asks for approval      |
       v                         |
     Tool runs --> result -------+
```

The model never runs anything itself. It writes a request for a tool, and the Python code decides whether to run it. The result goes back to the model, which either calls another tool or answers you.

### Tools

| Tool | What it does | Needs approval |
|---|---|---|
| `read_file` | Reads a file | No |
| `list_files` | Lists files in a folder | No |
| `write_file` | Creates or replaces a file | Yes |
| `undo_write` | Restores the version before the last change | Yes |
| `validate_code` | Checks a file for syntax errors | No |
| `repair_code` | Fixes syntax errors in a file | Yes, when it saves through `write_file` |

### Project structure

| File in `src/theomita` | Purpose |
|---|---|
| `main.py` | Command line app, and where tools are registered |
| `agent.py` | The agent loop, conversation history and summaries |
| `tools.py` | `ToolRegistry`: checks arguments, asks for approval, runs tools |
| `code_tools.py` | Syntax checking and code repair |
| `file_tools.py` | Reading, listing and writing files |
| `workspace.py` | Keeps file access inside the project folder |
| `llm.py` | Loads and runs the local model |

## Safety

- **Approval is enforced in code, not in the prompt.** The model can ask to write a file, but `ToolRegistry` only does it if you type `yes`.
- **File tools stay inside your workspace.** Paths outside the folder you started Theomita from are refused.
- **Repairs are checked twice:** before you are asked to approve them, and again after the file is saved.
- **Changes can be undone.** The old version of a file is saved in `.theomita/backups` before each change. Undo cannot remove a newly created file.

## Limitations

- Code repair works on Python syntax errors only. It does not find logic bugs.
- It cannot run your code or terminal commands yet.
- It works only on Apple Silicon Macs.
- The full change is shown only for repairs. Other file writes show just the filename when asking for approval.
- A local 14B model makes mistakes, so check its work.
- The full change is shown only for repairs. Other file writes show just the filename when asking for approval.

## About the name

Theomita is inspired by the Greek words *thea* (goddess) and *meidiama* (smile): "smile of the goddess".
