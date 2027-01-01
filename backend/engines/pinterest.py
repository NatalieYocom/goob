import httpx

from ._common import searxng_search

ENGINE_NAME = "pinterest"
ENGINE_LABEL = "Pinterest"
ENGINE_DOMAIN = "pinterest.com"
CATEGORY = "Media"
ALIASES = ["pin"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="pinterest.com",
      fallback_snippet="Pin or board on Pinterest.",
  )
