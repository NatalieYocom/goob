import httpx

from ._common import searxng_search

ENGINE_NAME = "npr"
ENGINE_LABEL = "NPR"
ENGINE_DOMAIN = "npr.org"
CATEGORY = "News"
ALIASES = ["np"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="npr.org",
      fallback_snippet="Story on NPR.",
  )
