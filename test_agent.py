from theomita.agent import Agent
from theomita.llm import LocalLLM
from theomita.tools import ToolRegistry
from pathlib import Path
from theomita.workspace import Workspace
from theomita.file_tools import read_file, list_files, write_file, preview_write, undo_write, preview_undo
from theomita.code_tools import validate_code, repair_code

llm = LocalLLM("mlx-community/Qwen3-14B-4bit")
tool_registry = ToolRegistry()
workspace = Workspace(Path.cwd())

tool_registry.register(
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

tool_registry.register(
    name="list_files",
    func=lambda path=".": list_files(workspace, path),
    description="List all files in a directory inside the current workspace.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "The directory path to list. Defaults to the workspace root."
            }
        },
        "required": []
    }
)

tool_registry.register(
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

tool_registry.register(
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
    }
)

tool_registry.register(
    name="repair_code",
    func=lambda path, language: repair_code(llm, tool_registry, path, language),
    description="Repair syntax errors in a source file. Generate a fix, asks the user for approval, save it and validates it.",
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
    }
)

tool_registry.register(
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

agent = Agent(llm, tool_registry)

# response = agent.run("Explain what is python in 2 lines")
#print(response)

# available_tools = agent.get_available_tools()
#print(available_tools)

#print(llm.tokenizer.chat_template)

# message = [
#     {"role": "user", "content": "Read README.md"}
# ]

# prompt = llm.tokenizer.apply_chat_template(
#     message,
#     tools = agent.get_available_tools(),
#     tokenize=False,
#     add_generation_prompt=True
# )

#print(prompt)

# response = llm.generate(prompt)
#print(response)

# tool_call = agent.parse_tool_call(response)
#print(tool_call)

# result = agent.execute_tool(tool_call)
#print(result)

# message.append({
#     "role": "assistant",
#     "content": "",
#     "tool_calls": [
#         {
#             "function": {
#                 "name": tool_call["name"],
#                 "arguments": tool_call["arguments"]
#             }
#         }
#     ]
# })
# message.append({"role": "tool", "content": result})
# #print(message)

# prompt = llm.tokenizer.apply_chat_template(
#     message,
#     tools = agent.get_available_tools(),
#     tokenize=False,
#     add_generation_prompt=True
# )

# final_response = llm.generate(prompt)
# print(final_response)

# response = agent.run("Read README.md")
# print(response)

# tool_call = {
#     "name": "unknown_tool",
#     "arguments": {}
# }

# print(agent.execute_tool(tool_call))

# print(tool_registry.execute("read_file", path="README.md"))
# print(tool_registry.execute("read_file", path=123))

# tool_call = {
#     "name": "read_file",
#     "arguments": {"path": 123}
# }

# result = agent.execute_tool(tool_call)
# print(result)

# response = agent.run("Read README.md using the read_file tool")
# print(response)

# invalid_tool_call = {
#     "name": "read_file",
#     "arguments": {"path": 123}
# }

# result = agent.execute_tool(invalid_tool_call)

# messages = [
#     {"role": "system", "content": "You are a helpful coding assistant."},
#     {"role": "user", "content": "Read README.md."},
#     {
#         "role": "assistant",
#         "content": "",
#         "tool_calls": [
#             {
#                 "function": {
#                     "name": "read_file",
#                     "arguments": {"path": 123}
#                 }
#             }
#         ]
#     },
#     {
#         "role": "tool",
#         "name": "read_file",
#         "content": str(result)
#     }
# ]

# prompt = llm.tokenizer.apply_chat_template(
#     messages,
#     tools=agent.get_available_tools(),
#     tokenize=False,
#     add_generation_prompt=True
# )

# response = llm.generate(prompt)

# tool_call = agent.parse_tool_call(response)

# result = agent.execute_tool(tool_call)

# print(result)

# agent.run("Read README.md")
# print(len(agent.messages))
# agent.reset()
# print(agent.messages)

# agent.run("Read README.md")

# for message in agent.history():
#     print(message)

# print(agent.get_last_response())

# print(type(llm.model))
# print(llm.model)

# print(llm.tokenizer)
# print(llm.tokenizer.model_max_length)

# print(agent.count_tokens())

# agent.reset()

# agent.run("Read README.md")
# agent.run("What is the project structure?")
# agent.run("Explain the workspace class.")

# agent.max_context_tokens = 200

# print("Before:", agent.count_tokens())
# agent.manage_context()
# print("After:", agent.count_tokens())
# print("Messages:", len(agent.messages))


# agent.reset()

# agent.messages.extend([
#     {"role": "user", "content": "First question"},
#     {"role": "assistant", "content": "First answer"},
#     {"role": "user", "content": "Second question"},
#     {"role": "assistant", "content": "Second answer"},
#     {"role": "user", "content": "Latest question"},
#     {"role": "assistant", "content": "Latest answer"},
# ])

# agent.max_context_tokens = 200

# print("Before:", agent.count_tokens())

# agent.manage_context()

# print("After:", agent.count_tokens())

# for message in agent.messages:
#     print(message["role"], ":", message["content"])

# agent.reset()

# agent.messages.extend([
#     {"role": "user", "content": "My project is Theomita."},
#     {"role": "assistant", "content": "Understood. It's a local coding agent."},
#     {"role": "user", "content": "I use Python and MLX."},
#     {"role": "assistant", "content": "Got it. Your agent uses local inference."},
#     {"role": "user", "content": "Keep the latest request."},
# ])

# agent.max_context_tokens = 200

# agent.manage_context()

# for message in agent.messages:
#     print(message["role"], ":", message["content"])

# agent.messages.extend([
#     {"role": "user", "content": "My project is Theomita, a local coding agent built using Python."},
#     {"role": "assistant", "content": "Theomita uses MLX and Qwen3-14B for local language model inference."},

#     {"role": "user", "content": "I am building a tool registry to manage tools such as reading and writing files."},
#     {"role": "assistant", "content": "The tool registry stores functions, descriptions, and JSON schemas."},

#     {"role": "user", "content": "I also implemented workspace isolation to prevent accessing files outside the project directory."},
#     {"role": "assistant", "content": "The Workspace class resolves paths and validates that they remain inside the workspace."},

#     {"role": "user", "content": "Next, I want to implement terminal execution and internet search tools."},
#     {"role": "assistant", "content": "Those tools can extend Theomita into a more capable coding agent."},

#     {"role": "user", "content": "Keep this latest request in context."}
# ])


# agent.max_context_tokens = 150
# print("Messages before:", len(agent.messages))
# print(agent.messages)
# agent.manage_context()
# print("Messages after:", len(agent.messages))
# print(agent.messages)
# print("\nStored memory:")
# print(agent.memory)
# for message in agent.messages:
#     print(message["role"], ":", message["content"])

# print("First memory:", agent.memory)

# agent.memory += "\nAdditional memory: Terminal execution is planned."

# Simulate a new conversation
# agent.messages.extend([
#     {"role": "user", "content": "I implemented a file writing tool that allows Theomita to create and update files inside the workspace."},
#     {"role": "assistant", "content": "The write_file tool uses the workspace resolver to ensure that all file operations remain inside the project directory."},

#     {"role": "user", "content": "I am planning to implement terminal execution using Python subprocess."},
#     {"role": "assistant", "content": "The terminal tool should capture stdout, stderr, return codes, and enforce execution timeouts."},

#     {"role": "user", "content": "I also want to add internet search so Theomita can retrieve external documentation."},
#     {"role": "assistant", "content": "Internet search will allow the agent to gather information beyond its local workspace."}
# ])

# agent.manage_context()

# print("Final memory:", agent.memory)
# print("\n--- SECOND SUMMARIZATION ---")
# print("Messages before:", len(agent.messages))

# agent.manage_context()

# print("Messages after:", len(agent.messages))
# print("Updated memory:", agent.memory)

# print("Updated memory:", agent.memory)

# messages = agent.messages.copy()

# if agent.memory:
#     messages[0] = {
#         "role": "system",
#         "content": (
#             agent.messages[0]["content"]
#             + "\n\nPrevious conversation summary: "
#             + agent.memory
#         )
#     }

# print("Memory exists:", bool(agent.memory))
# print("Memory content:", repr(agent.memory))
# print("Temporary messages:", messages)

# prompt = agent.llm.tokenizer.apply_chat_template(
#     messages,
#     tools=agent.get_available_tools(),
#     tokenize=False,
#     add_generation_prompt=True
# )

# # print(prompt)

# print("\n--- MEMORY RETRIEVAL TEST ---")

# print("Stored memory:", agent.memory)

# agent.messages = [
#     {"role": "system", "content": "You are a helpful coding assistant."},
#     {
#         "role": "user",
#         "content": "What technologies is Theomita built with, and which features are planned?"
#     }
# ]

# response = agent.run(
#     "What technologies is Theomita built with, and which features are planned?"
# )

# print("\nAgent response:", response)

# print("\n--- TOOL CALLING TEST ---")

# agent.reset()

# response = agent.run(
#     "Read README.md using the read_file tool and explain what the project is about."
# )

# print("\nAgent response:", response)

# response = agent.run(
#     "Show me all files and directories in this project."
# )

# print("\nAgent response:", response)

# response = agent.run(
#     "List the project files, then read README.md and explain the project."
# )
# print("\n--- MESSAGE HISTORY ---")

# for message in agent.messages:
#     print(message)
# print("\nAgent response:", response)

# print(llm.tokenizer.chat_template)

# mock_response = """
# <tool_call>
# {"name": "list_files", "arguments": {"path": "."}}
# </tool_call>

# <tool_call>
# {"name": "read_file", "arguments": {"path": "README.md"}}
# </tool_call>
# """

# tool_calls = agent.parse_tool_calls(mock_response)

# print(tool_calls)
# print("Number of tool calls:", len(tool_calls))

# from theomita.file_tools import write_file

# result = write_file(
#     workspace,
#     "test_output.txt",
#     "Hello from Theomita!"
# )

# print(result)

# print(read_file(workspace, "test_output.txt"))

# response = agent.run(
#     "Create a file called hello.txt containing 'Hello from Theomita AI Agent'."
# )

# print("\nAgent response:", response)

# print("\nFile verification:")
# print(read_file(workspace, "hello.txt"))

# response = agent.run(
#     "Check whether invalid.py has valid Python syntax."
# )

# print("\nAgent response:", response)


print(agent.run("Change hi.py so it prints welcome."))
print(agent.run("Undo that change."))
print("\nhi.py now contains:", read_file(workspace, "hi.py"))

