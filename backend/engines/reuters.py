import httpx

from ._common import searxng_search

ENGINE_NAME = "reuters"
ENGINE_LABEL = "Reuters"
ENGINE_DOMAIN = "reuters.com"
CATEGORY = "News"
ALIASES = ["reu"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="reuters.com",
      fallback_snippet="Report on Reuters.",
  )
