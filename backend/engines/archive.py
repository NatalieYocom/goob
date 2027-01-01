import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "archive"
ENGINE_LABEL = "Internet Archive"
ENGINE_DOMAIN = "archive.org"
CATEGORY = "Reference"
ALIASES = ["ia", "internetarchive"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://archive.org/advancedsearch.php",
      params={
          "q": query,
          "rows": MAX_RESULTS,
          "output": "json",
          "fl[]": ["identifier", "title", "description", "creator", "year", "mediatype"],
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for doc in r.json().get("response", {}).get("docs", []):
    ident = doc.get("identifier")
    if not ident:
      continue
    desc = doc.get("description")
    if isinstance(desc, list):
      desc = " ".join(str(x) for x in desc)
    creator = doc.get("creator")
    if isinstance(creator, list):
      creator = ", ".join(str(x) for x in creator[:2])
    results.append(
        make_result(
            title=doc.get("title") or ident,
            url=f"https://archive.org/details/{ident}",
            snippet=desc or "Archived item on archive.org.",
            source=ENGINE_NAME,
            meta={
                "author": creator,
                "date": str(doc["year"]) if doc.get("year") else None,
                "category": doc.get("mediatype"),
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
      site="archive.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
