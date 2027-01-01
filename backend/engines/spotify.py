import httpx

from ._common import searxng_search

ENGINE_NAME = "spotify"
ENGINE_LABEL = "Spotify"
ENGINE_DOMAIN = "open.spotify.com"
CATEGORY = "Media"
ALIASES = ["spf"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="open.spotify.com",
      fallback_snippet="Track, album, or podcast on Spotify.",
  )
