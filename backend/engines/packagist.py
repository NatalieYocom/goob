import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "packagist"
ENGINE_LABEL = "Packagist"
ENGINE_DOMAIN = "packagist.org"
CATEGORY = "Dev"
ALIASES = ["php", "composer"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://packagist.org/search.json",
      params={"q": query, "per_page": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for pkg in r.json().get("results", [])[:MAX_RESULTS]:
    url = pkg.get("url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=pkg.get("name") or url,
            url=url,
            snippet=pkg.get("description") or "PHP package on Packagist.",
            source=ENGINE_NAME,
            meta={"downloads": pkg.get("downloads")},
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
      site="packagist.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
