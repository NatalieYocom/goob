from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wikipedia"
ENGINE_LABEL = "Wikipedia"
ENGINE_DOMAIN = "wikipedia.org"
CATEGORY = "Reference"
ALIASES = ["wp", "wiki"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://en.wikipedia.org/w/api.php",
      params={
          "action": "query",
          "list": "search",
          "srsearch": query,
          "srlimit": MAX_RESULTS,
          "utf8": 1,
          "format": "json",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("query", {}).get("search", []):
    title = item.get("title") or ""
    if not title:
      continue
    url = f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=item.get("snippet") or "Wikipedia article.",
            source=ENGINE_NAME,
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "wikipedia",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      site=None,
      domain_filter="wikipedia.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
