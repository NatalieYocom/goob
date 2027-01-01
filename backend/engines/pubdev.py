import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "pubdev"
ENGINE_LABEL = "pub.dev"
ENGINE_DOMAIN = "pub.dev"
CATEGORY = "Dev"
ALIASES = ["dart", "flutter"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://pub.dev/api/search",
      params={"q": query},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for pkg in r.json().get("packages", [])[:MAX_RESULTS]:
    name = pkg.get("package") or ""
    if not name:
      continue
    results.append(
        make_result(
            title=name,
            url=f"https://pub.dev/packages/{name}",
            snippet="Dart / Flutter package on pub.dev.",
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
      site="pub.dev",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
