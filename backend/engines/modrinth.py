import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "modrinth"
ENGINE_LABEL = "Modrinth"
ENGINE_DOMAIN = "modrinth.com"
CATEGORY = "More"
ALIASES = ["mc", "mods"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.modrinth.com/v2/search",
      params={"query": query, "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for hit in r.json().get("hits", []):
    slug = hit.get("slug") or hit.get("project_id") or ""
    if not slug:
      continue
    ptype = hit.get("project_type") or "mod"
    results.append(
        make_result(
            title=hit.get("title") or slug,
            url=f"https://modrinth.com/{ptype}/{slug}",
            snippet=hit.get("description") or "Minecraft project on Modrinth.",
            source=ENGINE_NAME,
            meta={
                "author": hit.get("author"),
                "downloads": hit.get("downloads"),
                "category": ptype,
                "thumbnail": hit.get("icon_url"),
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
      site="modrinth.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
