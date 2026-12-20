from theomita.llm import LocalLLM
from theomita.tools import ToolRegistry
import re
import json

class Agent:
    def __init__(self, llm: LocalLLM, tool_registry: ToolRegistry):
        self.llm = llm
        self.tool_registry = tool_registry
        self.messages = [
            {"role": "system", "content": "You are a helpful coding assistant."}
        ]
        self.max_context_tokens = 100_000
        self.memory = ""

    def run(self, user_message: str) -> str:

        self.messages.append(
            {"role": "user", "content": user_message}
        )

        self.manage_context()

        max_iterations = 5
        iteration = 0
        while iteration < max_iterations:

           #1. Formatting conversation for Qwen3
            messages = self.messages.copy()
            if self.memory:
                messages[0] = {
                    "role": "system",
                    "content": (
                        self.messages[0]["content"]
                        + "\n\nPrevious conversation Summary:\n"
                        + self.memory
                    )
                }

            # print("Stored Memory: ", self.memory)
            # print("Messages sent to LLM: ", messages)
            prompt = self.llm.tokenizer.apply_chat_template(
                messages,
                tools = self.get_available_tools(),
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False
            )

            #2. Generate response from LLM
            response = self.llm.generate(prompt)

            #3. Check if the model requested a tool call
            tool_call = self.parse_tool_call(response)

            # If no tool call is requested, return the response
            if not tool_call:
                self.messages.append(
                    {"role": "assistant", 
                    "content": response}
                    )
                return response

            # 4. Record assistant message with tool call
            self.messages.append({
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "function": {
                            "name": tool_call["name"],
                            "arguments": tool_call["arguments"]
                        }
                    }
                ]
            })

            # 5. Execute the tool call
            result = self.execute_tool(tool_call)   

            # 6. Record the tool's response
            self.messages.append({"role": "tool", 
                             "content": str(result),
                             "name": tool_call["name"]})

            iteration += 1

        return "Maximum tool-call iterations reached."
        
    def get_available_tools(self):
        return self.tool_registry.get_definitions()

    def parse_tool_call(self, response: str):
        match = re.search(
            r"<tool_call>\s*(.*?)\s*</tool_call>",
            response,
            re.DOTALL
            )

        if not match:
            return None

        return json.loads(match.group(1))

    def execute_tool(self, tool_call: dict):
        name = tool_call["name"]
        arguments = tool_call["arguments"]

        try:
            return self.tool_registry.execute(name, **arguments)
        except Exception as e:
            return f"Tool execution failed: {str(e)}"

    def reset(self):
        self.messages = [
            {"role": "system", "content": "You are a helpful coding assistant."}
        ]

    def history(self):
        return self.messages

    def get_last_response(self):
        for message in reversed(self.messages):
            if message["role"] == "assistant" and message.get("content"):
                return message["content"]

    def count_tokens(self):
        prompt = self.llm.tokenizer.apply_chat_template(
            self.messages,
            tools=self.get_available_tools(),
            tokenize=True,
            add_generation_prompt=True
        )
        return len(prompt)

    def manage_context(self):

        while self.count_tokens() > self.max_context_tokens:

            # 1. Find the latest user message 
            latest_user_index = max(
                (
                    i for i, message in enumerate(self.messages)
                    if message["role"] == "user"
                ),
                default = None
            )

            # print("BEFORE:")
            # for i, message in enumerate(self.messages):
            #     print(i, message["role"], message.get("content", ""))
    
            # print("Latest user index:", latest_user_index)

            if latest_user_index is None:
                break

            # 2. Find the oldest user message
            user_index = next(
                (
                    i for i, message in enumerate(self.messages)
                    if message["role"] == "user"
                ),
                None
            )

            # Never remove the latest message 
            if user_index is None or user_index == latest_user_index:
                break

            # 3. Find the midpoint 
            cutoff_index = (user_index + latest_user_index)//2

            # 4. Find the new boundary
            next_user_index = next(
                (
                    i for i in range(cutoff_index+1, latest_user_index)
                    if self.messages[i]["role"] == "user"
                ),
                latest_user_index
            )

            # 5. Select older conversation
            old_messages = self.messages[user_index:next_user_index]

            old_conversation = "\n".join(
                f"{m['role']}: {m.get('content', '')}"
                for m in old_messages
            )

            old_token_count = len(self.llm.tokenizer.encode(old_conversation))

            # 6. Try summarization if have messages long enough
            summary = None

            # print("Total context tokens:", self.count_tokens())
            # print("Old conversation tokens:", old_token_count)
            # print("Should summarize:", old_token_count >= 50)

            if old_token_count >= 50:
                summary = self.summarize_history(old_messages)
                # print("Generated summary:", repr(summary))

                # if summary:
                #     print("Summary tokens:", len(self.llm.tokenizer.encode(summary)))
                #     print("Old tokens:", old_token_count)

            # 7. Replace with summary if it reduces tokens
            if summary:
                summary_token_count = len(
                    self.llm.tokenizer.encode(summary)
                )

                previous_memory_tokens = len(
                    self.llm.tokenizer.encode(self.memory)
                ) if self.memory else 0

                total_old_tokens = previous_memory_tokens + old_token_count

                # print("Previous memory tokens:", previous_memory_tokens)
                # print("Total old tokens:", total_old_tokens)
                # print("New summary tokens:", summary_token_count)

                if summary_token_count < total_old_tokens:
                    self.memory = summary

                    del self.messages[user_index:next_user_index]
                    continue

            # Fallback: preserve history rather than silently losing it
            break

    def summarize_history(self, messages: list) -> str:

        conversation = ""

        for message in messages:
            if message["role"] in ["user", "assistant"]:
                conversation += f"{message['role']}: {message['content']}\n"

        if self.memory:
            conversation = (
                f"Previous memory:\n{self.memory}\n\n"
                f"New conversation:\n{conversation}"
            )

        prompt = f"""
        Convert the conversation below into a compact factual memory.

        Return ONLY these sections:

        Project:
        Implemented:
        Planned:
        Technologies:

        Rules:
        - Maximum 60 words total.
        - Extract all explicitly stated facts, including future plans.
        - Never omit planned features.
        - Preserve all existing memory unless explicitly contradicted.
        - Preserve implemented vs planned status.
        - Do not repeat information.
        - Do not explain your process.
        - Do not include introductions or conclusions.

        Conversation:
        {conversation}

        Memory:
        """

        messages = [
            {"role": "user", "content": prompt}
        ]

        formatted_prompt = self.llm.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )

        return self.llm.generate(formatted_prompt, max_tokens=250)
