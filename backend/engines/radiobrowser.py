import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "radiobrowser"
ENGINE_LABEL = "Radio Browser"
ENGINE_DOMAIN = "radio-browser.info"
CATEGORY = "Media"
ALIASES = ["radio", "rb"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://de1.api.radio-browser.info/json/stations/search",
      params={"name": query, "limit": MAX_RESULTS, "order": "votes", "reverse": "true"},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for st in r.json()[:MAX_RESULTS]:
    url = st.get("homepage") or st.get("url_resolved") or ""
    if not url:
      continue
    tags = st.get("tags") or ""
    country = st.get("country") or ""
    codec = st.get("codec") or ""
    bitrate = st.get("bitrate")
    meta_cat = " · ".join(
        p for p in [country, f"{codec} {bitrate}kbps" if bitrate else codec] if p
    )
    results.append(
        make_result(
            title=st.get("name") or url,
            url=url,
            snippet=tags or "Internet radio station.",
            source=ENGINE_NAME,
            meta={
                "category": meta_cat or None,
                "votes": st.get("votes"),
                "thumbnail": st.get("favicon") or None,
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
      site="radio-browser.info",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
