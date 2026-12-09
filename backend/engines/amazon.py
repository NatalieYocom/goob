import httpx

ENGINE_NAME = "amazon"
ENGINE_LABEL = "Amazon"
ALIASES = ["amz", "shop"]

HEADERS = {"User-Agent": "goof-search/1.0"}

SEARXNG_INSTANCES = [
    "https://searx.be",
    "https://search.sapti.me",
    "https://priv.au",
]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  scoped_query = f"site:amazon.com {query}"

  for base in SEARXNG_INSTANCES:
    try:
      r = await client.get(
          f"{base}/search",
          params={"q": scoped_query, "format": "json"},
          headers=HEADERS,
          timeout=4.5,
      )
      if r.status_code != 200:
        continue

      raw_results = r.json().get("results", [])
      results = []

      for item in raw_results:
        link = item.get("url", "")
        if "amazon." not in link:
          continue

        results.append({
            "title": item.get("title", "Amazon Product"),
            "url": link,
            "snippet": item.get("content") or "Product listing on Amazon.",
            "source": ENGINE_NAME,
            "meta": {
                "store": "Amazon",
            },
        })
        if len(results) >= 6:
          break

      if results:
        return results
    except Exception:
      continue

  return []
