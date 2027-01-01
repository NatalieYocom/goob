import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikivoyage"
ENGINE_LABEL = "Wikivoyage"
ENGINE_DOMAIN = "en.wikivoyage.org"
CATEGORY = "Reference"
ALIASES = ["wv", "travel"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "Travel guide on Wikivoyage."
  )
