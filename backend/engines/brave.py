import httpx

ENGINE_NAME = "brave"
ENGINE_LABEL = "Brave"
ALIASES = ["b", "br"]
ENGINE_DOMAIN = "brave.com"
ORDER = 3
INCLUDE_IN_ALL = True

SEARXNG_URL = "http://searxng:8080/search"


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    r = await client.get(
        SEARXNG_URL,
        params={
            "q": query,
            "format": "json",
            "engines": "brave",
            "language": "en",
        },
        timeout=2.2,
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
  except Exception:
    return []
