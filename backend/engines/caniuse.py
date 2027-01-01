import httpx

from ._common import searxng_search

ENGINE_NAME = "caniuse"
ENGINE_LABEL = "Can I Use"
ENGINE_DOMAIN = "caniuse.com"
CATEGORY = "Dev"
ALIASES = ["ciu"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="caniuse.com",
      fallback_snippet="Browser support table on Can I Use.",
  )
