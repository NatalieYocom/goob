import httpx

from ._common import searxng_search

ENGINE_NAME = "soundcloud"
ENGINE_LABEL = "SoundCloud"
ENGINE_DOMAIN = "soundcloud.com"
CATEGORY = "Media"
ALIASES = ["sc"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "soundcloud",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="soundcloud.com",
      fallback_snippet="Track on SoundCloud.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="soundcloud.com",
      fallback_snippet="Track on SoundCloud.",
  )
