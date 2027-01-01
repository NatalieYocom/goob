import httpx

from ._common import searxng_search

ENGINE_NAME = "guardian"
ENGINE_LABEL = "The Guardian"
ENGINE_DOMAIN = "theguardian.com"
CATEGORY = "News"
ALIASES = ["tgd"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="theguardian.com",
      fallback_snippet="Article in The Guardian.",
  )
