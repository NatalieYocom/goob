import httpx

ENGINE_NAME = "stackoverflow"
ENGINE_LABEL = "Stack Overflow"
ALIASES = ["so", "stack"]

SEARXNG_URL = "http://searxng:8080/search"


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
    if "stackoverflow.com" not in url:
      continue
    results.append({
        "title": item.get("title") or "Stack Overflow Question",
        "url": url,
        "snippet": item.get("content") or "Stack Overflow Q&A.",
        "source": ENGINE_NAME,
        "meta": {},
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    results = await _query_searxng(client, query, "stackoverflow")
    if results:
      return results
  except Exception:
    pass

  try:
    return await _query_searxng(
        client, f"site:stackoverflow.com {query}", "google,bing,duckduckgo"
    )
  except Exception:
    return []
