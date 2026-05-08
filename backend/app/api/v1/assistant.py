from fastapi import APIRouter
from pydantic import BaseModel

from app.core.container import registry

router = APIRouter()


class AssistantQuery(BaseModel):
    prompt: str
    context: dict | None = None


class AssistantResponse(BaseModel):
    content: str
    provider: str
    sources: list[dict] = []


@router.post("/ask")
async def ask_assistant(query: AssistantQuery) -> AssistantResponse:
    llm = registry.get("llm_provider")
    web_search = registry.get_optional("web_search_provider")

    search_results = []
    if web_search:
        try:
            results = await web_search.search(query.prompt, max_results=4)
            if results:
                context = query.context or {}
                context["web_sources"] = [
                    {"title": r.title, "url": r.url, "content": r.content[:500]}
                    for r in results
                ]
                query.context = context
                search_results = [
                    {"title": r.title, "url": r.url}
                    for r in results
                ]
        except Exception:
            pass

    response = await llm.ask(query.prompt, query.context)
    return AssistantResponse(
        content=response.content,
        provider=response.provider,
        sources=search_results,
    )
