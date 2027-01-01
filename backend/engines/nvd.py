import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "nvd"
ENGINE_LABEL = "NVD CVEs"
ENGINE_DOMAIN = "nvd.nist.gov"
CATEGORY = "Dev"
ALIASES = ["cve", "vuln"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://services.nvd.nist.gov/rest/json/cves/2.0",
      params={"keywordSearch": query, "resultsPerPage": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.8,
  )
  r.raise_for_status()

  results = []
  for entry in r.json().get("vulnerabilities", [])[:MAX_RESULTS]:
    cve = entry.get("cve") or {}
    cve_id = cve.get("id") or ""
    if not cve_id:
      continue
    descs = cve.get("descriptions") or []
    desc = next((d.get("value") for d in descs if d.get("lang") == "en"), "")
    published = (cve.get("published") or "")[:10]
    results.append(
        make_result(
            title=cve_id,
            url=f"https://nvd.nist.gov/vuln/detail/{cve_id}",
            snippet=desc or "Vulnerability record on NVD.",
            source=ENGINE_NAME,
            meta={"date": published},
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
      site="nvd.nist.gov",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
