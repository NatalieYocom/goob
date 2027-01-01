import httpx

from ._common import searxng_search

ENGINE_NAME = "arstechnica"
ENGINE_LABEL = "Ars Technica"
ENGINE_DOMAIN = "arstechnica.com"
CATEGORY = "News"
ALIASES = ["ars"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="arstechnica.com",
      fallback_snippet="Article on Ars Technica.",
  )
