import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "npm"
ENGINE_LABEL = "npm"
ENGINE_DOMAIN = "npmjs.com"
CATEGORY = "Dev"
ALIASES = ["node"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://registry.npmjs.org/-/v1/search",
      params={"text": query, "size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for obj in r.json().get("objects", []):
    pkg = obj.get("package") or {}
    name = pkg.get("name") or ""
    url = (pkg.get("links") or {}).get("npm") or (
        f"https://www.npmjs.com/package/{name}" if name else ""
    )
    if not url:
      continue
    version = pkg.get("version") or ""
    title = f"{name}@{version}" if version else name
    publisher = (pkg.get("publisher") or {}).get("username")
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=pkg.get("description") or "npm package.",
            source=ENGINE_NAME,
            meta={"author": publisher},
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
      site="npmjs.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
