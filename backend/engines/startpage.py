import httpx

from ._common import searxng_search

ENGINE_NAME = "startpage"
ENGINE_LABEL = "Startpage"
ENGINE_DOMAIN = "startpage.com"
CATEGORY = "Web"
ALIASES = ["sp"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "startpage",
      ENGINE_NAME,
      fallback_engines="duckduckgo,google",
  )
