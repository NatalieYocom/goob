import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "scryfall"
ENGINE_LABEL = "Scryfall (MTG)"
ENGINE_DOMAIN = "scryfall.com"
CATEGORY = "More"
ALIASES = ["mtg", "cards"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.scryfall.com/cards/search",
      params={"q": query},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for card in r.json().get("data", [])[:MAX_RESULTS]:
    url = card.get("scryfall_uri") or ""
    if not url:
      continue
    mana = card.get("mana_cost") or ""
    type_line = card.get("type_line") or ""
    oracle = card.get("oracle_text") or ""
    uris = card.get("image_uris") or {}
    thumb = uris.get("small") or (
        ((card.get("card_faces") or [{}])[0].get("image_uris") or {}).get("small")
    )
    results.append(
        make_result(
            title=f"{card.get('name', url)} {mana}".strip(),
            url=url,
            snippet=f"{type_line} — {oracle}" if oracle else type_line,
            source=ENGINE_NAME,
            meta={
                "category": card.get("set_name"),
                "price": f"${(card.get('prices') or {}).get('usd')}"
                if (card.get("prices") or {}).get("usd")
                else None,
                "thumbnail": thumb,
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
      site="scryfall.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
