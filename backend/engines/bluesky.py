import httpx

from ._common import searxng_search

ENGINE_NAME = "bluesky"
ENGINE_LABEL = "Bluesky"
ENGINE_DOMAIN = "bsky.app"
CATEGORY = "Social"
ALIASES = ["bsky"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="bsky.app",
      fallback_snippet="Post on Bluesky.",
  )
