import httpx

from ._common import searxng_search

ENGINE_NAME = "gentoo"
ENGINE_LABEL = "Gentoo Wiki"
ENGINE_DOMAIN = "wiki.gentoo.org"
CATEGORY = "Dev"
ALIASES = ["gw"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="wiki.gentoo.org",
      fallback_snippet="Documentation on Gentoo Wiki.",
  )
