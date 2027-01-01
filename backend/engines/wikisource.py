import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikisource"
ENGINE_LABEL = "Wikisource"
ENGINE_DOMAIN = "en.wikisource.org"
CATEGORY = "Reference"
ALIASES = ["ws"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "Source text on Wikisource."
  )
