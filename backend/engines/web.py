import httpx

ENGINE_NAME = "web"
ENGINE_LABEL = "Web"
ALIASES = ["w", "net"]

HEADERS = {"User-Agent": "goof-search/1.0"}
SEARXNG_INSTANCES = [
    "https://searx.be",
    "https://search.sapti.me",
    "https://priv.au",
]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  for base in SEARXNG_INSTANCES:
    try:
      r = await client.get(
          f"{base}/search",
          params={"q": query, "format": "json"},
          headers=HEADERS,
          timeout=4.5,
      )
      if r.status_code != 200:
        continue
      results = []
      for item in r.json().get("results", [])[:8]:
        if item.get("url"):
          results.append({
              "title": item.get("title", "Web Result"),
              "url": item["url"],
              "snippet": item.get("content") or "",
              "source": ENGINE_NAME,
              "meta": {},
          })
      if results:
        return results
    except Exception:
      continue
  return []
