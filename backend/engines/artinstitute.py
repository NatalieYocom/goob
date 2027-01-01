import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "artinstitute"
ENGINE_LABEL = "Art Institute"
ENGINE_DOMAIN = "artic.edu"
CATEGORY = "Media"
ALIASES = ["aic", "art"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.artic.edu/api/v1/artworks/search",
      params={
          "q": query,
          "limit": MAX_RESULTS,
          "fields": "id,title,artist_title,date_display,medium_display,image_id",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for art in r.json().get("data", []):
    art_id = art.get("id")
    if not art_id:
      continue
    img_id = art.get("image_id")
    thumb = (
        f"https://www.artic.edu/iiif/2/{img_id}/full/200,/0/default.jpg"
        if img_id
        else None
    )
    results.append(
        make_result(
            title=art.get("title") or f"Artwork {art_id}",
            url=f"https://www.artic.edu/artworks/{art_id}",
            snippet=art.get("medium_display") or "Artwork at Art Institute of Chicago.",
            source=ENGINE_NAME,
            meta={
                "author": art.get("artist_title"),
                "date": art.get("date_display"),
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
      site="artic.edu",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
