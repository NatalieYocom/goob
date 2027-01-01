from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wiktionary"
ENGINE_LABEL = "Wiktionary"
ENGINE_DOMAIN = "wiktionary.org"
CATEGORY = "Reference"
ALIASES = ["wt"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://en.wiktionary.org/w/api.php",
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
    url = f"https://en.wiktionary.org/wiki/{quote(title.replace(' ', '_'))}"
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=item.get("snippet") or "Wiktionary entry.",
            source=ENGINE_NAME,
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "wiktionary", ENGINE_NAME, domain_filter="wiktionary.org"
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
