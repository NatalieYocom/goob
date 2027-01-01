import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "openlibrary"
ENGINE_LABEL = "Open Library"
ENGINE_DOMAIN = "openlibrary.org"
CATEGORY = "Reference"
ALIASES = ["ol", "books"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://openlibrary.org/search.json",
      params={
          "q": query,
          "limit": MAX_RESULTS,
          "fields": "key,title,author_name,first_publish_year,cover_i,subject",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for doc in r.json().get("docs", []):
    key = doc.get("key")
    if not key:
      continue
    authors = ", ".join((doc.get("author_name") or [])[:3])
    subjects = ", ".join((doc.get("subject") or [])[:4])
    cover_i = doc.get("cover_i")
    thumb = f"https://covers.openlibrary.org/b/id/{cover_i}-S.jpg" if cover_i else None
    results.append(
        make_result(
            title=doc.get("title") or key,
            url=f"https://openlibrary.org{key}",
            snippet=f"Subjects: {subjects}" if subjects else "Book on Open Library.",
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "date": str(doc["first_publish_year"]) if doc.get("first_publish_year") else None,
                "thumbnail": thumb,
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
      site="openlibrary.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
