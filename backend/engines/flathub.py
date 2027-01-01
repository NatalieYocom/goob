import httpx

from ._common import searxng_search

ENGINE_NAME = "flathub"
ENGINE_LABEL = "Flathub"
ENGINE_DOMAIN = "flathub.org"
CATEGORY = "Dev"
ALIASES = ["flatpak", "fh"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="flathub.org",
      fallback_snippet="Linux app on Flathub.",
  )
