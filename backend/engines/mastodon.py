import httpx

from ._common import searxng_search

ENGINE_NAME = "mastodon"
ENGINE_LABEL = "Mastodon"
ENGINE_DOMAIN = "mastodon.social"
CATEGORY = "Social"
ALIASES = ["masto"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="mastodon.social",
      fallback_snippet="Post on Mastodon.",
  )
