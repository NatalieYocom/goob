import httpx

from ._common import searxng_search

ENGINE_NAME = "pypi"
ENGINE_LABEL = "PyPI"
ENGINE_DOMAIN = "pypi.org"
CATEGORY = "Dev"
ALIASES = ["pip"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="pypi.org",
      fallback_snippet="Python package on PyPI.",
  )
