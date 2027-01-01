import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wikidata"
ENGINE_LABEL = "Wikidata"
ENGINE_DOMAIN = "wikidata.org"
CATEGORY = "Reference"
ALIASES = ["wd"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://www.wikidata.org/w/api.php",
      params={
          "action": "wbsearchentities",
          "search": query,
          "language": "en",
          "limit": MAX_RESULTS,
          "format": "json",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("search", []):
    url = item.get("concepturi") or item.get("url") or ""
    if not url:
      continue
    if url.startswith("//"):
      url = "https:" + url
    results.append(
        make_result(
            title=item.get("label") or item.get("id") or url,
            url=url,
            snippet=item.get("description") or f"Wikidata item {item.get('id', '')}",
            source=ENGINE_NAME,
            meta={"category": item.get("id")},
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "wikidata", ENGINE_NAME, domain_filter="wikidata.org"
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
