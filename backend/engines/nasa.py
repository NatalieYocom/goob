from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "nasa"
ENGINE_LABEL = "NASA"
ENGINE_DOMAIN = "nasa.gov"
CATEGORY = "Science"
ALIASES = ["space"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://images-api.nasa.gov/search",
      params={"q": query, "page_size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("collection", {}).get("items", [])[:MAX_RESULTS]:
    data = (item.get("data") or [{}])[0]
    nasa_id = data.get("nasa_id") or ""
    if not nasa_id:
      continue
    thumb = next(
        (lnk.get("href") for lnk in (item.get("links") or []) if lnk.get("href")),
        None,
    )
    results.append(
        make_result(
            title=data.get("title") or nasa_id,
            url=f"https://images.nasa.gov/details/{quote(nasa_id)}",
            snippet=data.get("description") or "NASA media archive item.",
            source=ENGINE_NAME,
            meta={
                "date": (data.get("date_created") or "")[:10],
                "category": data.get("media_type"),
                "thumbnail": thumb,
            },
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
      site="nasa.gov",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
