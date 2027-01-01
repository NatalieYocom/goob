import httpx

from ._common import MAX_RESULTS, format_duration, make_result, safe_search, searxng_search

ENGINE_NAME = "dailymotion"
ENGINE_LABEL = "Dailymotion"
ENGINE_DOMAIN = "dailymotion.com"
CATEGORY = "Media"
ALIASES = ["dm"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.dailymotion.com/videos",
      params={
          "search": query,
          "limit": MAX_RESULTS,
          "fields": "title,url,description,duration,thumbnail_240_url,owner.screenname",
      },
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for vid in r.json().get("list", []):
    url = vid.get("url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=vid.get("title") or url,
            url=url,
            snippet=vid.get("description") or "Video on Dailymotion.",
            source=ENGINE_NAME,
            meta={
                "channel": vid.get("owner.screenname"),
                "duration": format_duration(vid.get("duration")),
                "thumbnail": vid.get("thumbnail_240_url"),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "dailymotion",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      domain_filter="dailymotion.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
