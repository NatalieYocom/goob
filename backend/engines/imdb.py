from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "imdb"
ENGINE_LABEL = "IMDb"
ENGINE_DOMAIN = "imdb.com"
CATEGORY = "More"
ALIASES = ["movies"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  clean = query.strip().lower()
  if not clean:
    return []
  first = clean[0] if clean[0].isalnum() else "x"
  r = await client.get(
      f"https://v3.sg.media-imdb.com/suggestion/{first}/{quote(clean)}.json",
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("d", [])[:MAX_RESULTS]:
    item_id = item.get("id") or ""
    if not item_id:
      continue
    if item_id.startswith("nm"):
      url = f"https://www.imdb.com/name/{item_id}/"
    else:
      url = f"https://www.imdb.com/title/{item_id}/"
    cast = item.get("s") or ""
    q_type = item.get("q") or ""
    snippet = " · ".join(p for p in [q_type, cast] if p) or "IMDb entry."
    results.append(
        make_result(
            title=item.get("l") or item_id,
            url=url,
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "date": str(item["y"]) if item.get("y") else None,
                "thumbnail": (item.get("i") or {}).get("imageUrl"),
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
      site="imdb.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
