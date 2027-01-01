import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "steam"
ENGINE_LABEL = "Steam"
ENGINE_DOMAIN = "store.steampowered.com"
CATEGORY = "More"
ALIASES = ["games"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://store.steampowered.com/api/storesearch/",
      params={"term": query, "l": "en", "cc": "US"},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("items", [])[:MAX_RESULTS]:
    app_id = item.get("id")
    if not app_id:
      continue
    price_info = item.get("price") or {}
    if not price_info or price_info.get("final") == 0:
      price = "Free"
    else:
      final = price_info.get("final", 0) / 100
      currency = price_info.get("currency", "USD")
      price = f"{currency} {final:.2f}"
    results.append(
        make_result(
            title=item.get("name") or f"Steam App {app_id}",
            url=f"https://store.steampowered.com/app/{app_id}/",
            snippet=f"Game on Steam · {price}",
            source=ENGINE_NAME,
            meta={
                "price": price,
                "thumbnail": item.get("tiny_image"),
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
      site="store.steampowered.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
