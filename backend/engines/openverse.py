import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "openverse"
ENGINE_LABEL = "Openverse"
ENGINE_DOMAIN = "openverse.org"
CATEGORY = "Media"
ALIASES = ["ov", "cc"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.openverse.org/v1/images/",
      params={"q": query, "page_size": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for img in r.json().get("results", []):
    url = img.get("foreign_landing_url") or img.get("url") or ""
    if not url:
      continue
    license_name = img.get("license") or ""
    src_name = img.get("source") or ""
    snippet = " · ".join(p for p in [f"License: {license_name.upper()}" if license_name else "", src_name] if p)
    results.append(
        make_result(
            title=img.get("title") or url,
            url=url,
            snippet=snippet or "Openly licensed image on Openverse.",
            source=ENGINE_NAME,
            meta={
                "author": img.get("creator"),
                "thumbnail": img.get("thumbnail") or img.get("url"),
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
      site="openverse.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
