import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "openalex"
ENGINE_LABEL = "OpenAlex"
ENGINE_DOMAIN = "openalex.org"
CATEGORY = "Science"
ALIASES = ["oa", "scholar"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.openalex.org/works",
      params={"search": query, "per-page": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for work in r.json().get("results", []):
    url = work.get("doi") or work.get("id") or ""
    if not url:
      continue
    authors = ", ".join(
        (a.get("author") or {}).get("display_name", "")
        for a in (work.get("authorships") or [])[:3]
        if (a.get("author") or {}).get("display_name")
    )
    venue = (
        ((work.get("primary_location") or {}).get("source") or {}).get("display_name")
        or "Scholarly publication."
    )
    results.append(
        make_result(
            title=work.get("display_name") or work.get("title") or url,
            url=url,
            snippet=venue,
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": str(work["publication_year"]) if work.get("publication_year") else None,
                "citations": work.get("cited_by_count"),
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
      site="scholar.google.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
