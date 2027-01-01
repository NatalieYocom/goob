import httpx

from ._common import searxng_search

ENGINE_NAME = "letterboxd"
ENGINE_LABEL = "Letterboxd"
ENGINE_DOMAIN = "letterboxd.com"
CATEGORY = "More"
ALIASES = ["lbox"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="letterboxd.com",
      fallback_snippet="Film page on Letterboxd.",
  )
