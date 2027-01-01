import httpx

from ._common import searxng_search

ENGINE_NAME = "lobsters"
ENGINE_LABEL = "Lobsters"
ENGINE_DOMAIN = "lobste.rs"
CATEGORY = "Dev"
ALIASES = ["lb"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="lobste.rs",
      fallback_snippet="Tech discussion on Lobsters.",
  )
