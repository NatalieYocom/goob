import re
import httpx

ENGINE_NAME = "reddit"
ENGINE_LABEL = "Reddit"
ENGINE_DOMAIN = "reddit.com"
ALIASES = ["r"]

SEARXNG_URL = "http://searxng:8080/search"


def _extract_subreddit(url: str) -> str:
  m = re.search(r"reddit\.com/(r/[^/]+)", url)
  return m.group(1) if m else ""


async def _query_searxng(
    client: httpx.AsyncClient, query: str, engines: str
) -> list[dict]:
  r = await client.get(
      SEARXNG_URL,
      params={
          "q": query,
          "format": "json",
          "engines": engines,
          "language": "en",
      },
      timeout=2.5,
  )
  r.raise_for_status()
  items = r.json().get("results", [])

  results = []
  for item in items:
    url = item.get("url", "")
    if "reddit.com" not in url:
      continue
    sub = _extract_subreddit(url)
    results.append({
        "title": item.get("title") or "Reddit Thread",
        "url": url,
        "snippet": item.get("content")
        or (f"Discussion on {sub}" if sub else "Reddit post."),
        "source": ENGINE_NAME,
        "meta": {"subreddit": sub} if sub else {},
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  # 1. Try SearXNG's native Reddit engine
  try:
    results = await _query_searxng(client, query, "reddit")
    if results:
      return results
  except Exception:
    pass

  # 2. Fallback to site-scoped search if Reddit rate-limits the datacenter IP
  try:
    return await _query_searxng(
        client, f"site:reddit.com {query}", "google,bing,duckduckgo"
    )
  except Exception:
    return []
