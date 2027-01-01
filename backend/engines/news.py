import httpx

from ._common import searxng_search

ENGINE_NAME = "news"
ENGINE_LABEL = "News"
ENGINE_DOMAIN = "news.google.com"
CATEGORY = "News"
ALIASES = ["gn", "googlenews"]


def _meta(item: dict, url: str) -> dict:
  return {"date": (item.get("publishedDate") or "")[:10]}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google news",
      ENGINE_NAME,
      fallback_engines="bing news,duckduckgo",
      meta_fn=_meta,
  )
