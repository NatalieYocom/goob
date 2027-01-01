import httpx

from ._common import searxng_search

ENGINE_NAME = "unsplash"
ENGINE_LABEL = "Unsplash"
ENGINE_DOMAIN = "unsplash.com"
CATEGORY = "Media"
ALIASES = ["uns", "photos"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="unsplash.com",
      fallback_snippet="Free photo on Unsplash.",
  )
