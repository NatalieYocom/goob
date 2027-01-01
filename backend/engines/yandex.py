import httpx

from ._common import searxng_search

ENGINE_NAME = "yandex"
ENGINE_LABEL = "Yandex"
ENGINE_DOMAIN = "yandex.com"
CATEGORY = "Web"
ALIASES = ["ydx", "ya"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "yandex", ENGINE_NAME, fallback_engines="bing,duckduckgo"
  )
