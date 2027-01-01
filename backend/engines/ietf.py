import httpx

from ._common import searxng_search

ENGINE_NAME = "ietf"
ENGINE_LABEL = "IETF RFCs"
ENGINE_DOMAIN = "datatracker.ietf.org"
CATEGORY = "Dev"
ALIASES = ["rfc", "rfcs"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="datatracker.ietf.org",
      fallback_snippet="RFC / Internet-Draft on IETF Datatracker.",
  )
