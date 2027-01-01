import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "gutenberg"
ENGINE_LABEL = "Project Gutenberg"
ENGINE_DOMAIN = "gutenberg.org"
CATEGORY = "Reference"
ALIASES = ["gb"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://gutendex.com/books",
      params={"search": query},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for book in r.json().get("results", [])[:MAX_RESULTS]:
    book_id = book.get("id")
    if not book_id:
      continue
    authors = ", ".join(a.get("name", "") for a in (book.get("authors") or [])[:2] if a.get("name"))
    subjects = ", ".join((book.get("subjects") or [])[:3])
    thumb = (book.get("formats") or {}).get("image/jpeg")
    results.append(
        make_result(
            title=book.get("title") or f"Book #{book_id}",
            url=f"https://www.gutenberg.org/ebooks/{book_id}",
            snippet=subjects or "Public domain ebook on Project Gutenberg.",
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "downloads": book.get("download_count"),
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
      site="gutenberg.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
