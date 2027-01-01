import httpx

from ._common import searxng_search

ENGINE_NAME = "fandom"
ENGINE_LABEL = "Fandom"
ENGINE_DOMAIN = "fandom.com"
CATEGORY = "Reference"
ALIASES = ["fnd"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="fandom.com",
      fallback_snippet="Wiki article on Fandom.",
  )
