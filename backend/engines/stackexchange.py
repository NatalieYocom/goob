import httpx

from ._common import searxng_search

ENGINE_NAME = "stackexchange"
ENGINE_LABEL = "Stack Exchange"
ENGINE_DOMAIN = "stackexchange.com"
CATEGORY = "Dev"
ALIASES = ["se"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="stackexchange.com",
      fallback_snippet="Stack Exchange Q&A.",
  )
