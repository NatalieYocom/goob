import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "wordpress"
ENGINE_LABEL = "WordPress Plugins"
ENGINE_DOMAIN = "wordpress.org"
CATEGORY = "Dev"
ALIASES = ["wporg"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.wordpress.org/plugins/info/1.2/",
      params={
          "action": "query_plugins",
          "request[search]": query,
          "request[per_page]": MAX_RESULTS,
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for p in r.json().get("plugins", [])[:MAX_RESULTS]:
    slug = p.get("slug") or ""
    if not slug:
      continue
    results.append(
        make_result(
            title=p.get("name") or slug,
            url=f"https://wordpress.org/plugins/{slug}/",
            snippet=p.get("short_description") or "WordPress plugin.",
            source=ENGINE_NAME,
            meta={
                "author": p.get("author"),
                "downloads": p.get("downloaded"),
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
      site="wordpress.org/plugins",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
