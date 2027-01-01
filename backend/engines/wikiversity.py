import httpx

from ._common import mediawiki_search

ENGINE_NAME = "wikiversity"
ENGINE_LABEL = "Wikiversity"
ENGINE_DOMAIN = "en.wikiversity.org"
CATEGORY = "Reference"
ALIASES = ["wku"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, ENGINE_DOMAIN, ENGINE_NAME, "Learning resource on Wikiversity."
  )
