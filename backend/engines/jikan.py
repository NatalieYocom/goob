import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "jikan"
ENGINE_LABEL = "MyAnimeList"
ENGINE_DOMAIN = "myanimelist.net"
CATEGORY = "More"
ALIASES = ["anime", "mal"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.jikan.moe/v4/anime",
      params={"q": query, "limit": MAX_RESULTS},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("data", []):
    url = item.get("url") or ""
    if not url:
      continue
    score = item.get("score")
    eps = item.get("episodes")
    thumb = ((item.get("images") or {}).get("jpg") or {}).get("image_url")
    results.append(
        make_result(
            title=item.get("title") or url,
            url=url,
            snippet=item.get("synopsis") or "Anime on MyAnimeList.",
            source=ENGINE_NAME,
            meta={
                "date": str(item["year"]) if item.get("year") else None,
                "rating": f"{score}/10" if score else None,
                "category": f"{eps} eps" if eps else item.get("type"),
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
      site="myanimelist.net",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
