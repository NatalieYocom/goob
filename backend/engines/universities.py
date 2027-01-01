import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "universities"
ENGINE_LABEL = "Universities"
ENGINE_DOMAIN = "universities.hipolabs.com"
CATEGORY = "Reference"
ALIASES = ["uni", "college"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://universities.hipolabs.com/search",
      params={"name": query},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for uni in r.json()[:MAX_RESULTS]:
    pages = uni.get("web_pages") or []
    url = pages[0] if pages else ""
    if not url:
      continue
    country = uni.get("country") or ""
    state = uni.get("state-province") or ""
    loc = ", ".join(p for p in [state, country] if p)
    results.append(
        make_result(
            title=uni.get("name") or url,
            url=url,
            snippet=f"University in {loc}" if loc else "Higher education institution.",
            source=ENGINE_NAME,
            meta={"category": country or None},
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      f"{query} university",
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
