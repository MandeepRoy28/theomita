from mlx_lm import load, generate as mlx_generate


class LocalLLM:
    def __init__(self, model_name: str):
        self.model, self.tokenizer = load(model_name)

    def generate(self, prompt: str, max_tokens: int = 4096) -> str:
        response = mlx_generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            verbose=False
        )
        return response