import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "itunes"
ENGINE_LABEL = "iTunes"
ENGINE_DOMAIN = "music.apple.com"
CATEGORY = "Media"
ALIASES = ["applemusic", "podcasts"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://itunes.apple.com/search",
      params={"term": query, "limit": MAX_RESULTS},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("results", []):
    url = (
        item.get("trackViewUrl")
        or item.get("collectionViewUrl")
        or item.get("artistViewUrl")
        or ""
    )
    if not url:
      continue
    title = item.get("trackName") or item.get("collectionName") or item.get("artistName") or url
    collection = item.get("collectionName") or ""
    genre = item.get("primaryGenreName") or ""
    snippet = " · ".join(p for p in [collection, genre] if p) or "Apple Music / iTunes item."
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "author": item.get("artistName"),
                "date": (item.get("releaseDate") or "")[:10],
                "thumbnail": item.get("artworkUrl100"),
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
      site="music.apple.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
