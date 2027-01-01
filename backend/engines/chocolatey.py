import httpx

from ._common import searxng_search

ENGINE_NAME = "chocolatey"
ENGINE_LABEL = "Chocolatey"
ENGINE_DOMAIN = "community.chocolatey.org"
CATEGORY = "Dev"
ALIASES = ["choco"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="community.chocolatey.org",
      fallback_snippet="Windows package on Chocolatey.",
  )
