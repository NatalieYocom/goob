import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "rubygems"
ENGINE_LABEL = "RubyGems"
ENGINE_DOMAIN = "rubygems.org"
CATEGORY = "Dev"
ALIASES = ["gem"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://rubygems.org/api/v1/search.json",
      params={"query": query},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for gem in r.json()[:MAX_RESULTS]:
    name = gem.get("name") or ""
    url = gem.get("project_uri") or (f"https://rubygems.org/gems/{name}" if name else "")
    if not url:
      continue
    version = gem.get("version") or ""
    results.append(
        make_result(
            title=f"{name} ({version})" if version else name,
            url=url,
            snippet=gem.get("info") or "Ruby gem.",
            source=ENGINE_NAME,
            meta={
                "downloads": gem.get("downloads"),
                "author": gem.get("authors"),
            },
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
      site="rubygems.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
