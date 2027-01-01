import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikiquote"
ENGINE_LABEL = "Wikiquote"
ENGINE_DOMAIN = "en.wikiquote.org"
CATEGORY = "Reference"
ALIASES = ["wq"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "Quotes on Wikiquote."
  )
