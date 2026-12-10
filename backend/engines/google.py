import httpx

ENGINE_NAME = "google"
ENGINE_LABEL = "Google"
ENGINE_DOMAIN = "google.com"
ALIASES = ["g"]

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
    if not url:
      continue
    results.append({
        "title": item.get("title") or url,
        "url": url,
        "snippet": item.get("content") or "",
        "source": ENGINE_NAME,
        "meta": {},
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    results = await _query_searxng(client, query, "google")
    if results:
      return results
  except Exception:
    pass

  # Fallback if Google rate-limits the datacenter IP
  try:
    return await _query_searxng(client, query, "bing,duckduckgo")
  except Exception:
    return []
