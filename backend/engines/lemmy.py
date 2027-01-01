import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "lemmy"
ENGINE_LABEL = "Lemmy"
ENGINE_DOMAIN = "lemmy.world"
CATEGORY = "Social"
ALIASES = ["lm"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://lemmy.world/api/v3/search",
      params={"q": query, "type_": "Posts", "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for entry in r.json().get("posts", []):
    post = entry.get("post") or {}
    counts = entry.get("counts") or {}
    community = entry.get("community") or {}
    url = post.get("ap_id") or post.get("url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=post.get("name") or url,
            url=url,
            snippet=post.get("body") or f"Post in !{community.get('name', 'lemmy')}",
            source=ENGINE_NAME,
            meta={
                "subreddit": f"!{community['name']}" if community.get("name") else None,
                "votes": counts.get("score"),
                "comments": counts.get("comments"),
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
      site="lemmy.world",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
