import httpx

from ._common import mediawiki_search

ENGINE_NAME = "pcgamingwiki"
ENGINE_LABEL = "PCGamingWiki"
ENGINE_DOMAIN = "pcgamingwiki.com"
CATEGORY = "More"
ALIASES = ["pcgw"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await mediawiki_search(
      client, query, "www.pcgamingwiki.com", ENGINE_NAME, "Game article on PCGamingWiki."
  )
