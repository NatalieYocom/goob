import httpx

ENGINE_NAME = "youtube"
ENGINE_LABEL = "YouTube"
ALIASES = ["yt", "video"]

HEADERS = {"User-Agent": "goof-search/1.0"}

# Public Piped API instances (tried in order if one is busy)
PIPED_INSTANCES = [
    "https://pipedapi.kavin.rocks",
    "https://pipedapi.adminforge.de",
    "https://api.piped.private.coffee",
]


def _format_duration(seconds: int) -> str:
  if not seconds or seconds < 0:
    return ""
  mins, secs = divmod(seconds, 60)
  hours, mins = divmod(mins, 60)
  return f"{hours}:{mins:02d}:{secs:02d}" if hours else f"{mins}:{secs:02d}"


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  for base in PIPED_INSTANCES:
    try:
      r = await client.get(
          f"{base}/search",
          params={"q": query, "filter": "videos"},
          headers=HEADERS,
          timeout=4.0,
      )
      if r.status_code != 200:
        continue
      items = r.json().get("items", [])
      results = []

      for item in items:
        if item.get("type") != "stream":
          continue
        video_path = item.get("url", "")
        video_id = (
            video_path.split("v=")[-1] if "v=" in video_path else video_path
        )
        if not video_id:
          continue

        uploader = item.get("uploaderName", "YouTube Creator")
        duration = _format_duration(item.get("duration", 0))
        views = item.get("views", 0)
        desc = item.get("shortDescription") or f"Video by {uploader}"

        results.append({
            "title": item.get("title", "YouTube Video"),
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "snippet": desc[:200],
            "source": ENGINE_NAME,
            "meta": {
                "channel": uploader,
                "duration": duration,
                "views": views,
                "thumbnail": item.get("thumbnail"),
            },
        })
        if len(results) >= 6:
          break

      if results:
        return results
    except Exception:
      continue

  return []
