import httpx

from ._common import searxng_search

ENGINE_NAME = "medium"
ENGINE_LABEL = "Medium"
ENGINE_DOMAIN = "medium.com"
CATEGORY = "Social"
ALIASES = ["md"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="medium.com",
      fallback_snippet="Article on Medium.",
  )
