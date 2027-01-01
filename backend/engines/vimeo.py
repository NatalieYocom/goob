import httpx

from ._common import searxng_search

ENGINE_NAME = "vimeo"
ENGINE_LABEL = "Vimeo"
ENGINE_DOMAIN = "vimeo.com"
CATEGORY = "Media"
ALIASES = ["vm"]


def _meta(item: dict, url: str) -> dict:
  return {
      "channel": item.get("author"),
      "duration": item.get("length"),
      "thumbnail": item.get("thumbnail") or item.get("img_src"),
  }


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "vimeo",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="vimeo.com",
      meta_fn=_meta,
      fallback_snippet="Video on Vimeo.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="vimeo.com",
      meta_fn=_meta,
      fallback_snippet="Video on Vimeo.",
  )
