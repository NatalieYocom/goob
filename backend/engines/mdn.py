import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "mdn"
ENGINE_LABEL = "MDN Web Docs"
ENGINE_DOMAIN = "developer.mozilla.org"
CATEGORY = "Dev"
ALIASES = ["docs"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://developer.mozilla.org/api/v1/search",
      params={"q": query, "locale": "en-US", "size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for doc in r.json().get("documents", [])[:MAX_RESULTS]:
    mdn_url = doc.get("mdn_url") or ""
    if not mdn_url:
      continue
    results.append(
        make_result(
            title=doc.get("title") or mdn_url,
            url=f"https://developer.mozilla.org{mdn_url}",
            snippet=doc.get("summary") or "MDN Web Docs reference.",
            source=ENGINE_NAME,
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="developer.mozilla.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
