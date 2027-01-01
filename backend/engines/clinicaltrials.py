import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "clinicaltrials"
ENGINE_LABEL = "ClinicalTrials.gov"
ENGINE_DOMAIN = "clinicaltrials.gov"
CATEGORY = "Science"
ALIASES = ["trials", "ct"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://clinicaltrials.gov/api/v2/studies",
      params={"query.term": query, "pageSize": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for study in r.json().get("studies", [])[:MAX_RESULTS]:
    proto = study.get("protocolSection") or {}
    ident = proto.get("identificationModule") or {}
    status = (proto.get("statusModule") or {}).get("overallStatus")
    desc = (proto.get("descriptionModule") or {}).get("briefSummary") or ""
    nct = ident.get("nctId") or ""
    if not nct:
      continue
    results.append(
        make_result(
            title=ident.get("briefTitle") or nct,
            url=f"https://clinicaltrials.gov/study/{nct}",
            snippet=desc or "Clinical study on ClinicalTrials.gov.",
            source=ENGINE_NAME,
            meta={"category": status},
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
      site="clinicaltrials.gov",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
