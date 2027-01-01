import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "openfoodfacts"
ENGINE_LABEL = "Open Food Facts"
ENGINE_DOMAIN = "world.openfoodfacts.org"
CATEGORY = "Reference"
ALIASES = ["food", "off"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://world.openfoodfacts.org/cgi/search.pl",
      params={
          "search_terms": query,
          "search_simple": 1,
          "action": "process",
          "json": 1,
          "page_size": MAX_RESULTS,
          "fields": "product_name,brands,url,code,image_small_url,nutriscore_grade,categories",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.8,
  )
  r.raise_for_status()

  results = []
  for prod in r.json().get("products", [])[:MAX_RESULTS]:
    code = prod.get("code") or ""
    url = prod.get("url") or (
        f"https://world.openfoodfacts.org/product/{code}" if code else ""
    )
    if not url:
      continue
    name = prod.get("product_name") or code
    nutri = prod.get("nutriscore_grade")
    results.append(
        make_result(
            title=name,
            url=url,
            snippet=prod.get("categories") or "Food product on Open Food Facts.",
            source=ENGINE_NAME,
            meta={
                "author": prod.get("brands"),
                "category": f"Nutri-Score {nutri.upper()}" if nutri else None,
                "thumbnail": prod.get("image_small_url"),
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
      site="openfoodfacts.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
