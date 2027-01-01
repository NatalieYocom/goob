import httpx

from ._common import searxng_search

ENGINE_NAME = "pexels"
ENGINE_LABEL = "Pexels"
ENGINE_DOMAIN = "pexels.com"
CATEGORY = "Media"
ALIASES = ["px"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="pexels.com",
      fallback_snippet="Free photo or video on Pexels.",
  )
