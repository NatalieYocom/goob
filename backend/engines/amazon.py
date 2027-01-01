import httpx

from ._common import searxng_search

ENGINE_NAME = "amazon"
ENGINE_LABEL = "Amazon"
ENGINE_DOMAIN = "amazon.com"
CATEGORY = "More"
ALIASES = ["amz", "shop"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="amazon.com",
      fallback_snippet="Product listing on Amazon.",
  )
