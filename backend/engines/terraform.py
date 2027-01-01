import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "terraform"
ENGINE_LABEL = "Terraform Registry"
ENGINE_DOMAIN = "registry.terraform.io"
CATEGORY = "Dev"
ALIASES = ["tf"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://registry.terraform.io/v1/modules/search",
      params={"q": query, "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for mod in r.json().get("modules", [])[:MAX_RESULTS]:
    mod_id = mod.get("id") or ""
    if not mod_id:
      continue
    version = mod.get("version") or ""
    title = f"{mod_id} ({version})" if version else mod_id
    results.append(
        make_result(
            title=title,
            url=f"https://registry.terraform.io/modules/{mod_id}",
            snippet=mod.get("description") or "Terraform module.",
            source=ENGINE_NAME,
            meta={
                "downloads": mod.get("downloads"),
                "category": mod.get("provider"),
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
      site="registry.terraform.io",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
