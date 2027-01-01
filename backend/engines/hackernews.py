import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "hackernews"
ENGINE_LABEL = "Hacker News"
ENGINE_DOMAIN = "news.ycombinator.com"
CATEGORY = "Dev"
ALIASES = ["hn"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://hn.algolia.com/api/v1/search",
      params={"query": query, "hitsPerPage": MAX_RESULTS},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for hit in r.json().get("hits", []):
    object_id = hit.get("objectID")
    url = hit.get("url") or (
        f"https://news.ycombinator.com/item?id={object_id}" if object_id else ""
    )
    if not url:
      continue
    title = hit.get("title") or hit.get("story_title") or url
    snippet = hit.get("story_text") or hit.get("comment_text") or f"HN discussion by {hit.get('author', 'unknown')}"
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "author": hit.get("author"),
                "points": hit.get("points"),
                "comments": hit.get("num_comments"),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "hackernews",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      site=None,
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
