import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "podcasts"
ENGINE_LABEL = "Podcasts"
ENGINE_DOMAIN = "podcasts.apple.com"
CATEGORY = "Media"
ALIASES = ["pod", "podcast"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://itunes.apple.com/search",
      params={"term": query, "entity": "podcast", "limit": MAX_RESULTS},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("results", []):
    url = item.get("collectionViewUrl") or item.get("trackViewUrl") or ""
    if not url:
      continue
    count = item.get("trackCount")
    genre = item.get("primaryGenreName") or ""
    snippet = " · ".join(p for p in [genre, f"{count} episodes" if count else ""] if p)
    results.append(
        make_result(
            title=item.get("collectionName") or item.get("trackName") or url,
            url=url,
            snippet=snippet or "Podcast on Apple Podcasts.",
            source=ENGINE_NAME,
            meta={
                "author": item.get("artistName"),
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
      site="podcasts.apple.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
