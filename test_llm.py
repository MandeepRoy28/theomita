from theomita.llm import LocalLLM

MODEL = "mlx-community/Qwen3-14B-4bit"

llm = LocalLLM(MODEL)

response = llm.generate("Explain python decorators in simple terms.")

print("\nForge response:\n")
print(response)

