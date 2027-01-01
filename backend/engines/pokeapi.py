from urllib.parse import quote

import httpx

from ._common import USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "pokeapi"
ENGINE_LABEL = "PokéAPI"
ENGINE_DOMAIN = "pokeapi.co"
CATEGORY = "More"
ALIASES = ["pokemon", "poke"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  slug = query.strip().lower().replace(" ", "-")
  if not slug:
    return []
  r = await client.get(
      f"https://pokeapi.co/api/v2/pokemon/{quote(slug)}",
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()
  data = r.json()
  name = (data.get("name") or slug).title()
  pid = data.get("id")
  types = ", ".join((t.get("type") or {}).get("name", "").title() for t in data.get("types", []))
  height_m = (data.get("height") or 0) / 10
  weight_kg = (data.get("weight") or 0) / 10
  abilities = ", ".join(
      (a.get("ability") or {}).get("name", "").replace("-", " ").title()
      for a in data.get("abilities", [])[:3]
  )
  thumb = (data.get("sprites") or {}).get("front_default")
  snippet = f"#{pid} · Type: {types} · {height_m}m, {weight_kg}kg · Abilities: {abilities}"
  return [
      make_result(
          title=name,
          url=f"https://pokemondb.net/pokedex/{quote(slug)}",
          snippet=snippet,
          source=ENGINE_NAME,
          meta={"category": types or None, "thumbnail": thumb},
      )
  ]


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="pokemondb.net",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
