import httpx

from ._common import searxng_search

ENGINE_NAME = "go"
ENGINE_LABEL = "Go Packages"
ENGINE_DOMAIN = "pkg.go.dev"
CATEGORY = "Dev"
ALIASES = ["pkggo", "golang"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="pkg.go.dev",
      fallback_snippet="Go package documentation.",
  )
