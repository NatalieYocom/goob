import httpx

from ._common import searxng_search

ENGINE_NAME = "bandcamp"
ENGINE_LABEL = "Bandcamp"
ENGINE_DOMAIN = "bandcamp.com"
CATEGORY = "Media"
ALIASES = ["bc"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "bandcamp",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="bandcamp.com",
      fallback_snippet="Release on Bandcamp.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="bandcamp.com",
      fallback_snippet="Release on Bandcamp.",
  )
