import httpx

from ._common import searxng_search

ENGINE_NAME = "nix"
ENGINE_LABEL = "Nix Packages"
ENGINE_DOMAIN = "search.nixos.org"
CATEGORY = "Dev"
ALIASES = ["nixos", "nixpkgs"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="search.nixos.org",
      fallback_snippet="Package or option on NixOS.",
  )
