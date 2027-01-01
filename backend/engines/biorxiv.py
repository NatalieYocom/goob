import httpx

from ._common import searxng_search

ENGINE_NAME = "biorxiv"
ENGINE_LABEL = "bioRxiv"
ENGINE_DOMAIN = "biorxiv.org"
CATEGORY = "Science"
ALIASES = ["bio"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="biorxiv.org",
      fallback_snippet="Biology preprint on bioRxiv.",
  )
