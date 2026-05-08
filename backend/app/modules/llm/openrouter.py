import httpx

from app.modules.protocol import LLMProvider, LLMResponse


class OpenRouterProvider:
    def __init__(self, api_key: str, model: str = "openrouter/free"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://openrouter.ai/api/v1"

    async def ask(self, prompt: str, context: dict | None = None) -> LLMResponse:
        messages = [{"role": "user", "content": prompt}]
        if context:
            system = context.get("system")
            if system:
                messages.insert(0, {"role": "system", "content": system})
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": 1024,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            model_used = data.get("model", self.model)
            return LLMResponse(content=content, provider="openrouter", model=model_used)

    async def explain_metric(self, metric: str, value: float, ticker: str, context: str) -> str:
        prompt = (
            f"Explain the metric '{metric}' for {ticker}. "
            f"The value is {value}. Context: {context}. "
            "Provide a plain-english explanation suitable for a retail investor. "
            "Explain what this number means, whether it's good or bad, and why."
        )
        resp = await self.ask(prompt)
        return resp.content

    async def generate_report(self, prompt: str, context: dict | None = None) -> str:
        resp = await self.ask(prompt, context)
        return resp.content
