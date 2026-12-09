import asyncio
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


async def _fetch_instance(
    client: httpx.AsyncClient, base: str, scoped_query: str
) -> list[dict]:
  r = await client.get(
      f"{base}/search",
      params={"q": scoped_query, "format": "json"},
      headers=HEADERS,
      timeout=1.8,
  )
  r.raise_for_status()
  results = []
  for item in r.json().get("results", []):
    link = item.get("url", "")
    if "amazon." not in link:
      continue
    results.append({
        "title": item.get("title", "Amazon Product"),
        "url": link,
        "snippet": item.get("content") or "Product listing on Amazon.",
        "source": ENGINE_NAME,
        "meta": {"store": "Amazon"},
    })
    if len(results) >= 6:
      break
  if not results:
    raise ValueError("empty")
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  scoped = f"site:amazon.com {query}"
  tasks = [
      asyncio.create_task(_fetch_instance(client, base, scoped))
      for base in SEARXNG_INSTANCES
  ]
  try:
    for done in asyncio.as_completed(tasks):
      try:
        res = await done
        for t in tasks:
          t.cancel()
        return res
      except Exception:
        continue
  finally:
    for t in tasks:
      t.cancel()
  return []
