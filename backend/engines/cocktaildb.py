import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "cocktaildb"
ENGINE_LABEL = "TheCocktailDB"
ENGINE_DOMAIN = "thecocktaildb.com"
CATEGORY = "More"
ALIASES = ["cocktail", "drinks"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://www.thecocktaildb.com/api/json/v1/1/search.php",
      params={"s": query},
      timeout=2.5,
  )
  r.raise_for_status()

  drinks = r.json().get("drinks") or []
  results = []
  for d in drinks[:MAX_RESULTS]:
    drink_id = d.get("idDrink") or ""
    if not drink_id:
      continue
    meta_cat = " · ".join(p for p in [d.get("strAlcoholic"), d.get("strCategory")] if p)
    results.append(
        make_result(
            title=d.get("strDrink") or f"Drink {drink_id}",
            url=f"https://www.thecocktaildb.com/drink/{drink_id}",
            snippet=d.get("strInstructions") or "Drink recipe on TheCocktailDB.",
            source=ENGINE_NAME,
            meta={
                "category": meta_cat or None,
                "thumbnail": d.get("strDrinkThumb"),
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
      site="thecocktaildb.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
