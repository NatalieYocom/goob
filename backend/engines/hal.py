import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "hal"
ENGINE_LABEL = "HAL Archive"
ENGINE_DOMAIN = "hal.science"
CATEGORY = "Science"
ALIASES = ["halfr"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.archives-ouvertes.fr/search/",
      params={
          "q": query,
          "rows": MAX_RESULTS,
          "wt": "json",
          "fl": "title_s,uri_s,authFullName_s,publicationDateY_i,abstract_s",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for doc in r.json().get("response", {}).get("docs", []):
    url = doc.get("uri_s") or ""
    if not url:
      continue
    titles = doc.get("title_s") or []
    title = titles[0] if titles else url
    abstracts = doc.get("abstract_s") or []
    snippet = abstracts[0] if abstracts else "Open-access paper on HAL."
    authors = ", ".join((doc.get("authFullName_s") or [])[:3])
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": str(doc["publicationDateY_i"]) if doc.get("publicationDateY_i") else None,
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
      site="hal.science",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
