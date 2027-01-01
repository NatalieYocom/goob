import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "zenodo"
ENGINE_LABEL = "Zenodo"
ENGINE_DOMAIN = "zenodo.org"
CATEGORY = "Science"
ALIASES = ["zn"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://zenodo.org/api/records",
      params={"q": query, "size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for hit in r.json().get("hits", {}).get("hits", []):
    url = (hit.get("links") or {}).get("self_html") or hit.get("doi_url") or ""
    if not url:
      continue
    md = hit.get("metadata") or {}
    creators = ", ".join(
        c.get("name", "") for c in (md.get("creators") or [])[:3] if c.get("name")
    )
    results.append(
        make_result(
            title=md.get("title") or url,
            url=url,
            snippet=md.get("description") or "Research record on Zenodo.",
            source=ENGINE_NAME,
            meta={
                "author": creators,
                "date": md.get("publication_date"),
                "category": (md.get("resource_type") or {}).get("type"),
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
      site="zenodo.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
