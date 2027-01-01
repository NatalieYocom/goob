import httpx

from ._common import searxng_search

ENGINE_NAME = "genius"
ENGINE_LABEL = "Genius"
ENGINE_DOMAIN = "genius.com"
CATEGORY = "Media"
ALIASES = ["lyrics"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "genius",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="genius.com",
      fallback_snippet="Lyrics & annotations on Genius.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="genius.com",
      fallback_snippet="Lyrics & annotations on Genius.",
  )
