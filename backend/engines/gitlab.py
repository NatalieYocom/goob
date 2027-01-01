import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "gitlab"
ENGINE_LABEL = "GitLab"
ENGINE_DOMAIN = "gitlab.com"
CATEGORY = "Dev"
ALIASES = ["gl"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://gitlab.com/api/v4/projects",
      params={
          "search": query,
          "order_by": "star_count",
          "sort": "desc",
          "per_page": MAX_RESULTS,
          "visibility": "public",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for proj in r.json():
    url = proj.get("web_url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=proj.get("path_with_namespace") or proj.get("name") or url,
            url=url,
            snippet=proj.get("description") or "GitLab repository.",
            source=ENGINE_NAME,
            meta={"stars": proj.get("star_count")},
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "gitlab",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      domain_filter="gitlab.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
