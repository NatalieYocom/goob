import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "maps"
ENGINE_LABEL = "OpenStreetMap"
ENGINE_DOMAIN = "openstreetmap.org"
CATEGORY = "More"
ALIASES = ["osm", "openstreetmap"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://nominatim.openstreetmap.org/search",
      params={"q": query, "format": "json", "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for place in r.json():
    lat = place.get("lat")
    lon = place.get("lon")
    osm_type = place.get("osm_type")
    osm_id = place.get("osm_id")
    if osm_type and osm_id:
      url = f"https://www.openstreetmap.org/{osm_type}/{osm_id}"
    elif lat and lon:
      url = f"https://www.openstreetmap.org/#map=14/{lat}/{lon}"
    else:
      continue
    name = place.get("display_name") or url
    short_title = name.split(",")[0].strip()
    results.append(
        make_result(
            title=short_title,
            url=url,
            snippet=name,
            source=ENGINE_NAME,
            meta={"category": place.get("type")},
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
      site="openstreetmap.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
