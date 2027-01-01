import httpx

from ._common import searxng_search

ENGINE_NAME = "brave"
ENGINE_LABEL = "Brave"
ENGINE_DOMAIN = "brave.com"
CATEGORY = "Web"
ALIASES = ["br"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "brave", ENGINE_NAME, fallback_engines="duckduckgo,bing"
  )
