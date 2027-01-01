import httpx

from ._common import searxng_search

ENGINE_NAME = "qwant"
ENGINE_LABEL = "Qwant"
ENGINE_DOMAIN = "qwant.com"
CATEGORY = "Web"
ALIASES = ["qw"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "qwant", ENGINE_NAME, fallback_engines="duckduckgo,brave"
  )
