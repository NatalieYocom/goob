import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "ygoprodeck"
ENGINE_LABEL = "YGOPRODeck"
ENGINE_DOMAIN = "ygoprodeck.com"
CATEGORY = "More"
ALIASES = ["ygo", "yugioh"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://db.ygoprodeck.com/api/v7/cardinfo.php",
      params={"fname": query, "num": MAX_RESULTS, "offset": 0},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for card in r.json().get("data", [])[:MAX_RESULTS]:
    url = card.get("ygoprodeck_url") or ""
    if not url:
      continue
    imgs = card.get("card_images") or [{}]
    thumb = imgs[0].get("image_url_small")
    results.append(
        make_result(
            title=card.get("name") or url,
            url=url,
            snippet=card.get("desc") or card.get("type") or "Yu-Gi-Oh! card.",
            source=ENGINE_NAME,
            meta={"category": card.get("type"), "thumbnail": thumb},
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
      site="ygoprodeck.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
