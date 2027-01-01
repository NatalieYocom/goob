import httpx

from ._common import searxng_search

ENGINE_NAME = "yahoo"
ENGINE_LABEL = "Yahoo"
ENGINE_DOMAIN = "yahoo.com"
CATEGORY = "Web"
ALIASES = ["yh"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "yahoo", ENGINE_NAME, fallback_engines="bing,duckduckgo"
  )
