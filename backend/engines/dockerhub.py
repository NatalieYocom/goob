import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "dockerhub"
ENGINE_LABEL = "Docker Hub"
ENGINE_DOMAIN = "hub.docker.com"
CATEGORY = "Dev"
ALIASES = ["dh", "docker"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://hub.docker.com/v2/search/repositories/",
      params={"query": query, "page_size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for repo in r.json().get("results", []):
    name = repo.get("repo_name") or ""
    if not name:
      continue
    is_official = bool(repo.get("is_official"))
    url = (
        f"https://hub.docker.com/_/{name}"
        if is_official
        else f"https://hub.docker.com/r/{name}"
    )
    results.append(
        make_result(
            title=name,
            url=url,
            snippet=repo.get("short_description") or "Docker container image.",
            source=ENGINE_NAME,
            meta={
                "stars": repo.get("star_count"),
                "category": "Official" if is_official else None,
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
      site="hub.docker.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
