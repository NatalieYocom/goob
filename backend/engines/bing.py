import httpx

from ._common import searxng_search

ENGINE_NAME = "bing"
ENGINE_LABEL = "Bing"
ENGINE_DOMAIN = "bing.com"
CATEGORY = "Web"
ALIASES = ["b"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "bing", ENGINE_NAME, fallback_engines="duckduckgo,brave"
  )
