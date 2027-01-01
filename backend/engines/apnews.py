import httpx

from ._common import searxng_search

ENGINE_NAME = "apnews"
ENGINE_LABEL = "AP News"
ENGINE_DOMAIN = "apnews.com"
CATEGORY = "News"
ALIASES = ["ap"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="apnews.com",
      fallback_snippet="Story on AP News.",
  )
