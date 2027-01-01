import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "mangadex"
ENGINE_LABEL = "MangaDex"
ENGINE_DOMAIN = "mangadex.org"
CATEGORY = "More"
ALIASES = ["manga", "mdx"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.mangadex.org/manga",
      params={"title": query, "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("data", []):
    mid = item.get("id") or ""
    if not mid:
      continue
    attrs = item.get("attributes") or {}
    titles = attrs.get("title") or {}
    title = titles.get("en") or next(iter(titles.values()), mid)
    descs = attrs.get("description") or {}
    desc = descs.get("en") or next(iter(descs.values()), "Manga on MangaDex.")
    results.append(
        make_result(
            title=title,
            url=f"https://mangadex.org/title/{mid}",
            snippet=desc,
            source=ENGINE_NAME,
            meta={
                "date": str(attrs["year"]) if attrs.get("year") else None,
                "category": attrs.get("status"),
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
      site="mangadex.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
