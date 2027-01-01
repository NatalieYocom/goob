import re

import httpx

from ._common import searxng_search

ENGINE_NAME = "youtube"
ENGINE_LABEL = "YouTube"
ENGINE_DOMAIN = "youtube.com"
CATEGORY = "Media"
ALIASES = ["yt", "video"]

_VID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/)([a-zA-Z0-9_-]{11})")


def _yt_meta(item: dict, url: str) -> dict:
  m = _VID_RE.search(url)
  vid_id = m.group(1) if m else ""
  thumb = (
      item.get("thumbnail")
      or item.get("img_src")
      or (f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg" if vid_id else None)
  )
  return {
      "channel": item.get("author"),
      "duration": item.get("length"),
      "thumbnail": thumb,
  }


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "youtube",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="youtu",
      meta_fn=_yt_meta,
      fallback_snippet="Video on YouTube.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="youtube.com",
      meta_fn=_yt_meta,
      fallback_snippet="Video on YouTube.",
  )
