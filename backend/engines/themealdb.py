import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "themealdb"
ENGINE_LABEL = "TheMealDB"
ENGINE_DOMAIN = "themealdb.com"
CATEGORY = "More"
ALIASES = ["recipe", "recipes"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://www.themealdb.com/api/json/v1/1/search.php",
      params={"s": query},
      timeout=2.5,
  )
  r.raise_for_status()

  meals = r.json().get("meals") or []
  results = []
  for meal in meals[:MAX_RESULTS]:
    meal_id = meal.get("idMeal") or ""
    if not meal_id:
      continue
    url = meal.get("strSource") or f"https://www.themealdb.com/meal/{meal_id}"
    meta_cat = " · ".join(p for p in [meal.get("strArea"), meal.get("strCategory")] if p)
    results.append(
        make_result(
            title=meal.get("strMeal") or url,
            url=url,
            snippet=meal.get("strInstructions") or "Recipe on TheMealDB.",
            source=ENGINE_NAME,
            meta={
                "category": meta_cat or None,
                "thumbnail": meal.get("strMealThumb"),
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
      site="allrecipes.com",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
