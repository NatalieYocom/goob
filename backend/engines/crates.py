import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "crates"
ENGINE_LABEL = "crates.io"
ENGINE_DOMAIN = "crates.io"
CATEGORY = "Dev"
ALIASES = ["rs", "cargo"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://crates.io/api/v1/crates",
      params={"q": query, "per_page": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for crate in r.json().get("crates", []):
    name = crate.get("name") or ""
    if not name:
      continue
    version = crate.get("max_version") or crate.get("newest_version") or ""
    title = f"{name} v{version}" if version else name
    results.append(
        make_result(
            title=title,
            url=f"https://crates.io/crates/{name}",
            snippet=crate.get("description") or "Rust crate on crates.io.",
            source=ENGINE_NAME,
            meta={"downloads": crate.get("downloads")},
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
      site="crates.io",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
