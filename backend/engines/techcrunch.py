import httpx

from ._common import searxng_search

ENGINE_NAME = "techcrunch"
ENGINE_LABEL = "TechCrunch"
ENGINE_DOMAIN = "techcrunch.com"
CATEGORY = "News"
ALIASES = ["tc"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="techcrunch.com",
      fallback_snippet="Article on TechCrunch.",
  )
