import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "tvmaze"
ENGINE_LABEL = "TVMaze"
ENGINE_DOMAIN = "tvmaze.com"
CATEGORY = "More"
ALIASES = ["tv"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.tvmaze.com/search/shows",
      params={"q": query},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for entry in r.json()[:MAX_RESULTS]:
    show = entry.get("show") or {}
    url = show.get("url") or ""
    if not url:
      continue
    genres = ", ".join((show.get("genres") or [])[:3])
    rating = (show.get("rating") or {}).get("average")
    network = (show.get("network") or show.get("webChannel") or {}).get("name")
    results.append(
        make_result(
            title=show.get("name") or url,
            url=url,
            snippet=show.get("summary") or genres or "TV show on TVMaze.",
            source=ENGINE_NAME,
            meta={
                "date": (show.get("premiered") or "")[:4],
                "category": network or genres or None,
                "rating": f"{rating}/10" if rating else None,
                "thumbnail": (show.get("image") or {}).get("medium"),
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
      site="tvmaze.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
