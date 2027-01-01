import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wiby"
ENGINE_LABEL = "Wiby"
ENGINE_DOMAIN = "wiby.me"
CATEGORY = "Web"
ALIASES = ["wb", "smallweb"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://wiby.me/json/",
      params={"q": query},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()
  items = r.json()
  if not isinstance(items, list):
    return []

  results = []
  for item in items[:MAX_RESULTS]:
    url = item.get("URL") or item.get("url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=item.get("Title") or item.get("title") or url,
            url=url,
            snippet=item.get("Snippet") or item.get("snippet") or "",
            source=ENGINE_NAME,
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "duckduckgo,brave", ENGINE_NAME, fallback_engines=None
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
