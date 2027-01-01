import httpx

from ._common import searxng_search

ENGINE_NAME = "quora"
ENGINE_LABEL = "Quora"
ENGINE_DOMAIN = "quora.com"
CATEGORY = "Social"
ALIASES = ["qa"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="quora.com",
      fallback_snippet="Q&A on Quora.",
  )
