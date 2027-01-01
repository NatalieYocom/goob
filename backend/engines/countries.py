from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "countries"
ENGINE_LABEL = "Countries"
ENGINE_DOMAIN = "restcountries.com"
CATEGORY = "Reference"
ALIASES = ["country", "geo"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      f"https://restcountries.com/v3.1/name/{quote(query.strip())}",
      params={"fields": "name,capital,region,subregion,population,flags,maps"},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for c in r.json()[:MAX_RESULTS]:
    name = (c.get("name") or {}).get("common") or query
    capital = ", ".join(c.get("capital") or [])
    region = c.get("subregion") or c.get("region") or ""
    pop = c.get("population")
    url = (c.get("maps") or {}).get("openStreetMaps") or (
        f"https://en.wikipedia.org/wiki/{quote(name.replace(' ', '_'))}"
    )
    parts = []
    if capital:
      parts.append(f"Capital: {capital}")
    if region:
      parts.append(region)
    if isinstance(pop, int):
      parts.append(f"Population: {pop:,}")
    results.append(
        make_result(
            title=name,
            url=url,
            snippet=" · ".join(parts) or "Country profile.",
            source=ENGINE_NAME,
            meta={
                "category": region or None,
                "thumbnail": (c.get("flags") or {}).get("png"),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "wikipedia",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
