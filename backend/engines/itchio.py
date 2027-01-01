import httpx

from ._common import searxng_search

ENGINE_NAME = "itchio"
ENGINE_LABEL = "itch.io"
ENGINE_DOMAIN = "itch.io"
CATEGORY = "More"
ALIASES = ["itch"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="itch.io",
      fallback_snippet="Indie game on itch.io.",
  )
