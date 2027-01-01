import httpx

from ._common import MAX_RESULTS, USER_AGENT, format_duration, make_result, safe_search, searxng_search

ENGINE_NAME = "peertube"
ENGINE_LABEL = "PeerTube"
ENGINE_DOMAIN = "sepiasearch.org"
CATEGORY = "Media"
ALIASES = ["pt"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://sepiasearch.org/api/v1/search/videos",
      params={"search": query, "count": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for vid in r.json().get("data", []):
    url = vid.get("url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=vid.get("name") or url,
            url=url,
            snippet=vid.get("description") or "PeerTube video.",
            source=ENGINE_NAME,
            meta={
                "channel": (vid.get("account") or {}).get("displayName"),
                "duration": format_duration(vid.get("duration")),
                "views": vid.get("views"),
                "thumbnail": vid.get("thumbnailUrl"),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "peertube",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
