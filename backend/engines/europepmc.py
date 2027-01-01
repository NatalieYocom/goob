import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "europepmc"
ENGINE_LABEL = "Europe PMC"
ENGINE_DOMAIN = "europepmc.org"
CATEGORY = "Science"
ALIASES = ["epmc"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
      params={"query": query, "format": "json", "pageSize": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("resultList", {}).get("result", []):
    pmid = item.get("id")
    src = item.get("source") or "MED"
    doi = item.get("doi")
    url = (
        f"https://doi.org/{doi}"
        if doi
        else (f"https://europepmc.org/article/{src}/{pmid}" if pmid else "")
    )
    if not url:
      continue
    results.append(
        make_result(
            title=item.get("title") or url,
            url=url,
            snippet=item.get("journalTitle") or "Life sciences article on Europe PMC.",
            source=ENGINE_NAME,
            meta={
                "author": item.get("authorString"),
                "date": item.get("pubYear"),
                "citations": item.get("citedByCount"),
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
      site="europepmc.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
