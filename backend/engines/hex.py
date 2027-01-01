import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "hex"
ENGINE_LABEL = "Hex.pm"
ENGINE_DOMAIN = "hex.pm"
CATEGORY = "Dev"
ALIASES = ["elixir"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://hex.pm/api/packages",
      params={"search": query, "sort": "downloads"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for pkg in r.json()[:MAX_RESULTS]:
    name = pkg.get("name") or ""
    url = pkg.get("html_url") or (f"https://hex.pm/packages/{name}" if name else "")
    if not url:
      continue
    meta = pkg.get("meta") or {}
    downloads = (pkg.get("downloads") or {}).get("all")
    version = pkg.get("latest_version") or ""
    results.append(
        make_result(
            title=f"{name} ({version})" if version else name,
            url=url,
            snippet=meta.get("description") or "Elixir/Erlang package on Hex.pm.",
            source=ENGINE_NAME,
            meta={"downloads": downloads},
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="hex.pm",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
