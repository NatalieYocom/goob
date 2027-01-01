import httpx

from ._common import searxng_search

ENGINE_NAME = "theverge"
ENGINE_LABEL = "The Verge"
ENGINE_DOMAIN = "theverge.com"
CATEGORY = "News"
ALIASES = ["verge"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="theverge.com",
      fallback_snippet="Article on The Verge.",
  )
