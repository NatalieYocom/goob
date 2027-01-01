import httpx

from ._common import searxng_search

ENGINE_NAME = "bbc"
ENGINE_LABEL = "BBC News"
ENGINE_DOMAIN = "bbc.com"
CATEGORY = "News"
ALIASES = ["bb"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="bbc.com",
      fallback_snippet="Story on BBC News.",
  )
