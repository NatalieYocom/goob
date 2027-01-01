import httpx

from ._common import searxng_search

ENGINE_NAME = "debian"
ENGINE_LABEL = "Debian Packages"
ENGINE_DOMAIN = "packages.debian.org"
CATEGORY = "Dev"
ALIASES = ["deb"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="packages.debian.org",
      fallback_snippet="Package in Debian.",
  )
