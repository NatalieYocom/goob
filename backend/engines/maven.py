import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "maven"
ENGINE_LABEL = "Maven Central"
ENGINE_DOMAIN = "central.sonatype.com"
CATEGORY = "Dev"
ALIASES = ["mvn", "java"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://search.maven.org/solrsearch/select",
      params={"q": query, "rows": MAX_RESULTS, "wt": "json"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for doc in r.json().get("response", {}).get("docs", []):
    g = doc.get("g") or ""
    a = doc.get("a") or ""
    v = doc.get("latestVersion") or ""
    if not (g and a):
      continue
    url = f"https://central.sonatype.com/artifact/{g}/{a}"
    title = f"{g}:{a}" + (f" ({v})" if v else "")
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=f"Java artifact · group {g}, artifact {a}" + (f", latest {v}" if v else ""),
            source=ENGINE_NAME,
            meta={"category": doc.get("p")},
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
      site="mvnrepository.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
