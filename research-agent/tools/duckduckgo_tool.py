from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

try:
    from ddgs import DDGS
except ImportError:  # fallback for older installs
    from duckduckgo_search import DDGS


class DuckDuckGoInput(BaseModel):
    query: str = Field(..., description="The web search query to look up.")


class DuckDuckGoSearchTool(BaseTool):
    name: str = "DuckDuckGo Web Search"
    description: str = (
        "Searches the web with DuckDuckGo and returns titles, URLs and snippets. "
        "Use it to find current, factual information about the research topic."
    )
    args_schema: Type[BaseModel] = DuckDuckGoInput
    max_results: int = 5

    def _run(self, query: str) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=self.max_results))
        except Exception as exc:
            return f"Search failed: {exc}. Try a different query."

        if not results:
            return "No results found. Try a broader or differently worded query."

        formatted = []
        for i, item in enumerate(results, start=1):
            formatted.append(
                f"{i}. {item.get('title', 'Untitled')}\n"
                f"   URL: {item.get('href', '')}\n"
                f"   Snippet: {item.get('body', '')}"
            )
        return "\n\n".join(formatted)
