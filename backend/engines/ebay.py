import httpx

from ._common import searxng_search

ENGINE_NAME = "ebay"
ENGINE_LABEL = "eBay"
ENGINE_DOMAIN = "ebay.com"
CATEGORY = "More"
ALIASES = ["eb"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="ebay.com",
      fallback_snippet="Listing on eBay.",
  )
