import httpx

from ._common import searxng_search

ENGINE_NAME = "devto"
ENGINE_LABEL = "DEV.to"
ENGINE_DOMAIN = "dev.to"
CATEGORY = "Dev"
ALIASES = ["dev"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="dev.to",
      fallback_snippet="Article on DEV Community.",
  )
