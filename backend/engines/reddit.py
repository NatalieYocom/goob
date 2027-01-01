import re

import httpx

from ._common import searxng_search

ENGINE_NAME = "reddit"
ENGINE_LABEL = "Reddit"
ENGINE_DOMAIN = "reddit.com"
CATEGORY = "Social"
ALIASES = ["r", "re"]

_SUB_RE = re.compile(r"reddit\.com/(r/[^/]+)", re.IGNORECASE)


def _reddit_meta(item: dict, url: str) -> dict:
  m = _SUB_RE.search(url)
  return {"subreddit": m.group(1)} if m else {}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  results = await searxng_search(
      client,
      query,
      "reddit",
      ENGINE_NAME,
      fallback_engines=None,
      domain_filter="reddit.com",
      meta_fn=_reddit_meta,
      fallback_snippet="Reddit discussion.",
  )
  if results:
    return results
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="reddit.com",
      meta_fn=_reddit_meta,
      fallback_snippet="Reddit discussion.",
  )
