import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikibooks"
ENGINE_LABEL = "Wikibooks"
ENGINE_DOMAIN = "en.wikibooks.org"
CATEGORY = "Reference"
ALIASES = ["wkb"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "Open textbook on Wikibooks."
  )
