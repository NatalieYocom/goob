import httpx

from ._common import searxng_search

ENGINE_NAME = "repology"
ENGINE_LABEL = "Repology"
ENGINE_DOMAIN = "repology.org"
CATEGORY = "Dev"
ALIASES = ["rp"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="repology.org",
      fallback_snippet="Package version tracker on Repology.",
  )
