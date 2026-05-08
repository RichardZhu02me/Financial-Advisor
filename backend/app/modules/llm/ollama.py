import httpx

from app.modules.protocol import LLMProvider, LLMResponse


class OllamaProvider:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "gemma4:26b"):
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def ask(self, prompt: str, context: dict | None = None) -> LLMResponse:
        messages = [{"role": "user", "content": prompt}]
        if context:
            system = context.get("system")
            if system:
                messages.insert(0, {"role": "system", "content": system})
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                resp = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": False,
                        "options": {"num_predict": 1024},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                content = data["message"]["content"]
                return LLMResponse(content=content, provider="ollama", model=self.model)
            except (httpx.ConnectError, httpx.TimeoutException) as e:
                return LLMResponse(
                    content=f"Ollama unavailable ({str(e)}). Please ensure Ollama is running.",
                    provider="ollama_error",
                )

    async def explain_metric(self, metric: str, value: float, ticker: str, context: str) -> str:
        prompt = (
            f"Explain the metric '{metric}' for {ticker}. "
            f"The value is {value}. Context: {context}. "
            "Provide a plain-english explanation suitable for a retail investor."
        )
        resp = await self.ask(prompt)
        return resp.content

    async def generate_report(self, prompt: str, context: dict | None = None) -> str:
        resp = await self.ask(prompt, context)
        return resp.content
