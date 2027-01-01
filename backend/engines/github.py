import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "github"
ENGINE_LABEL = "GitHub"
ENGINE_DOMAIN = "github.com"
CATEGORY = "Dev"
ALIASES = ["gh", "code"]

GITHUB_API_URL = "https://api.github.com/search/repositories"
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "application/vnd.github+json",
}


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      GITHUB_API_URL,
      params={"q": query, "per_page": MAX_RESULTS, "sort": "stars", "order": "desc"},
      headers=HEADERS,
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for repo in r.json().get("items", []):
    url = repo.get("html_url", "")
    if not url:
      continue
    stars = repo.get("stargazers_count", 0)
    lang = repo.get("language")
    desc = (repo.get("description") or "").strip()
    results.append(
        make_result(
            title=repo.get("full_name") or url,
            url=url,
            snippet=desc or "GitHub repository.",
            source=ENGINE_NAME,
            meta={"stars": stars, "language": lang},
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
      site="github.com",
      fallback_snippet="GitHub repository.",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
