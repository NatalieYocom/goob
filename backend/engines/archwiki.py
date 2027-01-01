from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "archwiki"
ENGINE_LABEL = "ArchWiki"
ENGINE_DOMAIN = "wiki.archlinux.org"
CATEGORY = "Dev"
ALIASES = ["arch", "al"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://wiki.archlinux.org/api.php",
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
    url = f"https://wiki.archlinux.org/title/{quote(title.replace(' ', '_'))}"
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=item.get("snippet") or "ArchWiki article.",
            source=ENGINE_NAME,
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "arch linux wiki",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      domain_filter="wiki.archlinux.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
