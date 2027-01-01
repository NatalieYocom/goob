import httpx

from ._common import searxng_search

ENGINE_NAME = "google"
ENGINE_LABEL = "Google"
ENGINE_DOMAIN = "google.com"
CATEGORY = "Web"
ALIASES = ["g"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "google", ENGINE_NAME, fallback_engines="bing,duckduckgo"
  )
