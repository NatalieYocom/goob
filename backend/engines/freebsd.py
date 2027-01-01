import httpx

from ._common import searxng_search

ENGINE_NAME = "freebsd"
ENGINE_LABEL = "FreeBSD Docs"
ENGINE_DOMAIN = "docs.freebsd.org"
CATEGORY = "Dev"
ALIASES = ["fbsd"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="docs.freebsd.org",
      fallback_snippet="Documentation on FreeBSD.",
  )
