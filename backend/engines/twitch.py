import httpx

from ._common import searxng_search

ENGINE_NAME = "twitch"
ENGINE_LABEL = "Twitch"
ENGINE_DOMAIN = "twitch.tv"
CATEGORY = "Media"
ALIASES = ["tw"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="twitch.tv",
      fallback_snippet="Stream or channel on Twitch.",
  )
