import asyncio
import httpx

ENGINE_NAME = "youtube"
ENGINE_LABEL = "YouTube"
ALIASES = ["yt", "video"]

HEADERS = {"User-Agent": "goof-search/1.0"}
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


async def _fetch_instance(
    client: httpx.AsyncClient, base: str, query: str
) -> list[dict]:
  r = await client.get(
      f"{base}/search",
      params={"q": query, "filter": "videos"},
      headers=HEADERS,
      timeout=1.8,
  )
  r.raise_for_status()
  results = []
  for item in r.json().get("items", []):
    if item.get("type") != "stream":
      continue
    video_path = item.get("url", "")
    video_id = video_path.split("v=")[-1] if "v=" in video_path else video_path
    if not video_id:
      continue

    uploader = item.get("uploaderName", "YouTube Creator")
    results.append({
        "title": item.get("title", "YouTube Video"),
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "snippet": (item.get("shortDescription") or f"Video by {uploader}")[
            :200
        ],
        "source": ENGINE_NAME,
        "meta": {
            "channel": uploader,
            "duration": _format_duration(item.get("duration", 0)),
            "views": item.get("views", 0),
            "thumbnail": item.get("thumbnail"),
        },
    })
    if len(results) >= 6:
      break
  if not results:
    raise ValueError("empty")
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  tasks = [
      asyncio.create_task(_fetch_instance(client, base, query))
      for base in PIPED_INSTANCES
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
