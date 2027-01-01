import httpx

from ._common import searxng_search

ENGINE_NAME = "brew"
ENGINE_LABEL = "Homebrew"
ENGINE_DOMAIN = "formulae.brew.sh"
CATEGORY = "Dev"
ALIASES = ["homebrew"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="formulae.brew.sh",
      fallback_snippet="Homebrew formula or cask.",
  )
