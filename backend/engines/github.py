import httpx

ENGINE_NAME = "github"
ENGINE_LABEL = "GitHub"
ENGINE_DOMAIN = "github.com"
ALIASES = ["gh", "code"]

GITHUB_API_URL = "https://api.github.com/search/repositories"
SEARXNG_URL = "http://searxng:8080/search"

HEADERS = {
    "User-Agent": "goof-search/1.0",
    "Accept": "application/vnd.github+json",
}


async def _from_github_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      GITHUB_API_URL,
      params={"q": query, "per_page": 6, "sort": "stars", "order": "desc"},
      headers=HEADERS,
      timeout=2.0,
  )
  r.raise_for_status()
  items = r.json().get("items", [])

  results = []
  for repo in items:
    url = repo.get("html_url", "")
    if not url:
      continue

    stars = repo.get("stargazers_count", 0)
    lang = repo.get("language")
    desc = (repo.get("description") or "").strip()

    prefix_parts = [f"★ {stars:,}"]
    if lang:
      prefix_parts.append(lang)
    prefix = " · ".join(prefix_parts)

    snippet = f"{prefix} — {desc}" if desc else prefix

    results.append({
        "title": repo.get("full_name", "GitHub Repository"),
        "url": url,
        "snippet": snippet,
        "source": ENGINE_NAME,
        "meta": {
            "score": stars,
        },
    })
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      SEARXNG_URL,
      params={
          "q": f"site:github.com {query}",
          "format": "json",
          "engines": "google,bing,duckduckgo",
          "language": "en",
      },
      timeout=2.2,
  )
  r.raise_for_status()
  items = r.json().get("results", [])

  results = []
  for item in items:
    url = item.get("url", "")
    if "github.com" not in url:
      continue
    results.append({
        "title": item.get("title") or url,
        "url": url,
        "snippet": item.get("content") or "GitHub repository.",
        "source": ENGINE_NAME,
        "meta": {},
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    results = await _from_github_api(client, query)
    if results:
      return results
  except Exception:
    pass

  try:
    return await _from_searxng(client, query)
  except Exception:
    return []
