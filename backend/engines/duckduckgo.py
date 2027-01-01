import httpx

from ._common import searxng_search

ENGINE_NAME = "duckduckgo"
ENGINE_LABEL = "DuckDuckGo"
ENGINE_DOMAIN = "duckduckgo.com"
CATEGORY = "Web"
ALIASES = ["ddg"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "duckduckgo", ENGINE_NAME, fallback_engines="bing,brave"
  )
