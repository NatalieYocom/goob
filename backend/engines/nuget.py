import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "nuget"
ENGINE_LABEL = "NuGet"
ENGINE_DOMAIN = "nuget.org"
CATEGORY = "Dev"
ALIASES = ["ng", "dotnet"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://azuresearch-usnc.nuget.org/query",
      params={"q": query, "take": MAX_RESULTS},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for pkg in r.json().get("data", []):
    pkg_id = pkg.get("id") or ""
    if not pkg_id:
      continue
    version = pkg.get("version") or ""
    authors = ", ".join(pkg.get("authors") or [])
    results.append(
        make_result(
            title=f"{pkg_id} ({version})" if version else pkg_id,
            url=f"https://www.nuget.org/packages/{pkg_id}",
            snippet=pkg.get("description") or ".NET package on NuGet.",
            source=ENGINE_NAME,
            meta={
                "author": authors,
                "downloads": pkg.get("totalDownloads"),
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
      site="nuget.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
