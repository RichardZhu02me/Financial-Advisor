from duckduckgo_search import DDGS

from app.modules.protocol import WebSearchProvider, WebSearchResult


class DuckDuckGoProvider:
    async def search(self, query: str, max_results: int = 5) -> list[WebSearchResult]:
        try:
            import asyncio
            results = await asyncio.to_thread(
                lambda: list(DDGS().text(query, max_results=max_results))
            )
            return [
                WebSearchResult(
                    title=r.get("title", ""),
                    url=r.get("href", ""),
                    content=r.get("body", ""),
                )
                for r in results
            ]
        except Exception:
            return []
