import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wallhaven"
ENGINE_LABEL = "Wallhaven"
ENGINE_DOMAIN = "wallhaven.cc"
CATEGORY = "Media"
ALIASES = ["wh", "wallpapers"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://wallhaven.cc/api/v1/search",
      params={"q": query, "purity": "100"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for wall in r.json().get("data", [])[:MAX_RESULTS]:
    url = wall.get("url") or ""
    if not url:
      continue
    res = wall.get("resolution") or ""
    cat = wall.get("category") or ""
    thumb = (wall.get("thumbs") or {}).get("small")
    results.append(
        make_result(
            title=f"Wallpaper {wall.get('id', '')} ({res})" if res else f"Wallpaper {wall.get('id', '')}",
            url=url,
            snippet=f"{cat.title()} wallpaper · {res}" if cat and res else "Wallpaper on Wallhaven.",
            source=ENGINE_NAME,
            meta={
                "category": cat or None,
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
      site="wallhaven.cc",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
