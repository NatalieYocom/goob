import re
from urllib.parse import quote
import httpx

ENGINE_NAME = "wikipedia"
ENGINE_LABEL = "Wikipedia"
ALIASES = ["wiki"]

HEADERS = {"User-Agent": "goof-search/1.0 (stateless metasearch)"}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  # Fetch search matches + page extracts/thumbnails in one query
  url = "https://en.wikipedia.org/w/api.php"
  params = {
      "action": "query",
      "generator": "search",
      "gsrsearch": query,
      "gsrlimit": 6,
      "prop": "extracts|pageimages|info",
      "exintro": True,
      "explaintext": True,
      "exsentences": 2,
      "piprop": "thumbnail",
      "pithumbsize": 300,
      "inprop": "url",
      "format": "json",
  }
  r = await client.get(url, params=params, headers=HEADERS)
  r.raise_for_status()
  pages = r.json().get("query", {}).get("pages", {})

  # Preserve Wikipedia's relevance index order
  ordered_pages = sorted(pages.values(), key=lambda p: p.get("index", 999))
  results = []

  for page in ordered_pages:
    title = page.get("title", "")
    page_url = page.get(
        "fullurl"
    ) or f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
    snippet = re.sub(r"\s+", " ", page.get("extract", "")).strip()
    thumb = page.get("thumbnail", {}).get("source")

    results.append({
        "title": title,
        "url": page_url,
        "snippet": snippet or "Wikipedia article.",
        "source": ENGINE_NAME,
        "meta": {
            "thumbnail": thumb,
        },
    })

  return results
