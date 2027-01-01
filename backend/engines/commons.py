from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "commons"
ENGINE_LABEL = "Wikimedia Commons"
ENGINE_DOMAIN = "commons.wikimedia.org"
CATEGORY = "Media"
ALIASES = ["wikimedia", "images"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://commons.wikimedia.org/w/api.php",
      params={
          "action": "query",
          "generator": "search",
          "gsrsearch": query,
          "gsrnamespace": 6,
          "gsrlimit": MAX_RESULTS,
          "prop": "imageinfo",
          "iiprop": "url|extmetadata",
          "iiurlwidth": 240,
          "format": "json",
      },
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()
  pages = r.json().get("query", {}).get("pages", {})

  results = []
  for page in pages.values():
    title = page.get("title") or ""
    info = (page.get("imageinfo") or [{}])[0]
    url = info.get("descriptionurl") or (
        f"https://commons.wikimedia.org/wiki/{quote(title.replace(' ', '_'))}" if title else ""
    )
    if not url:
      continue
    ext = info.get("extmetadata") or {}
    desc = (ext.get("ImageDescription") or {}).get("value") or "Media file on Wikimedia Commons."
    results.append(
        make_result(
            title=title.removeprefix("File:"),
            url=url,
            snippet=desc,
            source=ENGINE_NAME,
            meta={"thumbnail": info.get("thumburl")},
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
      site="commons.wikimedia.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
