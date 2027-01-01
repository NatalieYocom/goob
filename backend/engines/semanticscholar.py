import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "semanticscholar"
ENGINE_LABEL = "Semantic Scholar"
ENGINE_DOMAIN = "semanticscholar.org"
CATEGORY = "Science"
ALIASES = ["s2"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.semanticscholar.org/graph/v1/paper/search",
      params={
          "query": query,
          "limit": MAX_RESULTS,
          "fields": "title,url,abstract,year,authors,citationCount",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for paper in r.json().get("data", []):
    url = paper.get("url") or ""
    if not url:
      continue
    authors = ", ".join(
        a.get("name", "") for a in (paper.get("authors") or [])[:3] if a.get("name")
    )
    results.append(
        make_result(
            title=paper.get("title") or url,
            url=url,
            snippet=paper.get("abstract") or "Research paper on Semantic Scholar.",
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": str(paper["year"]) if paper.get("year") else None,
                "citations": paper.get("citationCount"),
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
      site="semanticscholar.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
