import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikinews"
ENGINE_LABEL = "Wikinews"
ENGINE_DOMAIN = "en.wikinews.org"
CATEGORY = "News"
ALIASES = ["wn"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "News article on Wikinews."
  )
