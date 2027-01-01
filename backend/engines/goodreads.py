import httpx

from ._common import searxng_search

ENGINE_NAME = "goodreads"
ENGINE_LABEL = "Goodreads"
ENGINE_DOMAIN = "goodreads.com"
CATEGORY = "More"
ALIASES = ["gr"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="goodreads.com",
      fallback_snippet="Book and reviews on Goodreads.",
  )
