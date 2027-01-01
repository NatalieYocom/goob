import httpx

from ._common import searxng_search

ENGINE_NAME = "substack"
ENGINE_LABEL = "Substack"
ENGINE_DOMAIN = "substack.com"
CATEGORY = "Social"
ALIASES = ["ss"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="substack.com",
      fallback_snippet="Newsletter on Substack.",
  )
