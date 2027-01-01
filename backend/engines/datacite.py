import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "datacite"
ENGINE_LABEL = "DataCite"
ENGINE_DOMAIN = "commons.datacite.org"
CATEGORY = "Science"
ALIASES = ["dc"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.datacite.org/dois",
      params={"query": query, "page[size]": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("data", []):
    attrs = item.get("attributes") or {}
    doi = attrs.get("doi") or ""
    url = attrs.get("url") or (f"https://doi.org/{doi}" if doi else "")
    if not url:
      continue
    titles = attrs.get("titles") or []
    title = (titles[0] or {}).get("title") if titles else url
    creators = ", ".join(
        c.get("name", "") for c in (attrs.get("creators") or [])[:3] if c.get("name")
    )
    descs = attrs.get("descriptions") or []
    desc = (descs[0] or {}).get("description") if descs else attrs.get("publisher") or ""
    results.append(
        make_result(
            title=title or url,
            url=url,
            snippet=desc or "Research dataset on DataCite.",
            source=ENGINE_NAME,
            meta={
                "author": creators,
                "date": str(attrs["publicationYear"]) if attrs.get("publicationYear") else None,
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
      site="datacite.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
