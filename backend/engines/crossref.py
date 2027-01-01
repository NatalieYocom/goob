import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "crossref"
ENGINE_LABEL = "Crossref"
ENGINE_DOMAIN = "crossref.org"
CATEGORY = "Science"
ALIASES = ["cr", "doi"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.crossref.org/works",
      params={"query": query, "rows": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("message", {}).get("items", []):
    url = item.get("URL") or (
        f"https://doi.org/{item['DOI']}" if item.get("DOI") else ""
    )
    if not url:
      continue
    title_list = item.get("title") or []
    title = title_list[0] if title_list else url
    container = (item.get("container-title") or [None])[0]
    authors = ", ".join(
        f"{a.get('given', '')} {a.get('family', '')}".strip()
        for a in (item.get("author") or [])[:3]
    )
    year_parts = ((item.get("published") or {}).get("date-parts") or [[]])[0]
    year = str(year_parts[0]) if year_parts else None
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=container or item.get("abstract") or "DOI record on Crossref.",
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": year,
                "citations": item.get("is-referenced-by-count"),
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
      site="doi.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
