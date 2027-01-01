import httpx

from ._common import searxng_search

ENGINE_NAME = "sourcehut"
ENGINE_LABEL = "SourceHut"
ENGINE_DOMAIN = "git.sr.ht"
CATEGORY = "Dev"
ALIASES = ["srht"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="git.sr.ht",
      fallback_snippet="Repository on SourceHut.",
  )
