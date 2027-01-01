import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "codeberg"
ENGINE_LABEL = "Codeberg"
ENGINE_DOMAIN = "codeberg.org"
CATEGORY = "Dev"
ALIASES = ["cb"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://codeberg.org/api/v1/repos/search",
      params={"q": query, "sort": "stars", "order": "desc", "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for repo in r.json().get("data", []):
    url = repo.get("html_url") or ""
    if not url:
      continue
    results.append(
        make_result(
            title=repo.get("full_name") or url,
            url=url,
            snippet=repo.get("description") or "Codeberg repository.",
            source=ENGINE_NAME,
            meta={
                "stars": repo.get("stars_count"),
                "language": repo.get("language"),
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
      site="codeberg.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
