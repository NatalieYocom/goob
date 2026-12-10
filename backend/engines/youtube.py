import re
import httpx

ENGINE_NAME = "youtube"
ENGINE_LABEL = "YouTube"
ENGINE_DOMAIN = "youtube.com"
ALIASES = ["yt", "video"]

SEARXNG_URL = "http://searxng:8080/search"


def _extract_video_id(url: str) -> str:
  m = re.search(r"(?:v=|youtu\.be/|shorts/)([a-zA-Z0-9_-]{11})", url)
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
    if "youtube.com" not in url and "youtu.be" not in url:
      continue

    vid_id = _extract_video_id(url)
    thumb = (
        item.get("thumbnail")
        or item.get("img_src")
        or (f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg" if vid_id else None)
    )

    meta = {}
    if item.get("author"):
      meta["channel"] = item["author"]
    if item.get("length"):
      meta["duration"] = item["length"]
    if thumb:
      meta["thumbnail"] = thumb

    results.append({
        "title": item.get("title") or "YouTube Video",
        "url": url,
        "snippet": item.get("content") or "Video on YouTube.",
        "source": ENGINE_NAME,
        "meta": meta,
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  # 1. Try SearXNG's native YouTube engine
  try:
    results = await _query_searxng(client, query, "youtube")
    if results:
      return results
  except Exception:
    pass

  # 2. Fallback to site-scoped search if YouTube rate-limits the datacenter IP
  try:
    return await _query_searxng(
        client, f"site:youtube.com {query}", "google,bing,duckduckgo"
    )
  except Exception:
    return []
