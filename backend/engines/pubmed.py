import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "pubmed"
ENGINE_LABEL = "PubMed"
ENGINE_DOMAIN = "pubmed.ncbi.nlm.nih.gov"
CATEGORY = "Science"
ALIASES = ["pm", "med"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  search_r = await client.get(
      "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
      params={"db": "pubmed", "term": query, "retmax": MAX_RESULTS, "retmode": "json"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.0,
  )
  search_r.raise_for_status()
  ids = search_r.json().get("esearchresult", {}).get("idlist", [])
  if not ids:
    return []

  sum_r = await client.get(
      "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
      params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.0,
  )
  sum_r.raise_for_status()
  data = sum_r.json().get("result", {})

  results = []
  for pmid in ids:
    doc = data.get(pmid) or {}
    authors = ", ".join(a.get("name", "") for a in (doc.get("authors") or [])[:3] if a.get("name"))
    journal = doc.get("fulljournalname") or doc.get("source") or "PubMed article."
    results.append(
        make_result(
            title=doc.get("title") or f"PubMed #{pmid}",
            url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            snippet=journal,
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": doc.get("pubdate"),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "pubmed",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      domain_filter="pubmed",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
