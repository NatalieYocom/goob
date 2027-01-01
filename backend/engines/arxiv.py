import xml.etree.ElementTree as ET

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "arxiv"
ENGINE_LABEL = "arXiv"
ENGINE_DOMAIN = "arxiv.org"
CATEGORY = "Science"
ALIASES = ["arx", "papers"]

_NS = {"atom": "http://www.w3.org/2005/Atom"}


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://export.arxiv.org/api/query",
      params={"search_query": f"all:{query}", "start": 0, "max_results": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.8,
  )
  r.raise_for_status()
  root = ET.fromstring(r.text)

  results = []
  for entry in root.findall("atom:entry", _NS):
    url = (entry.findtext("atom:id", "", _NS) or "").strip()
    if not url:
      continue
    title = entry.findtext("atom:title", "", _NS) or url
    summary = entry.findtext("atom:summary", "", _NS) or "arXiv preprint."
    authors = [
        a.findtext("atom:name", "", _NS).strip()
        for a in entry.findall("atom:author", _NS)[:3]
    ]
    published = (entry.findtext("atom:published", "", _NS) or "")[:10]
    results.append(
        make_result(
            title=title,
            url=url,
            snippet=summary,
            source=ENGINE_NAME,
            meta={
                "author": ", ".join(a for a in authors if a),
                "date": published,
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "arxiv",
      ENGINE_NAME,
      fallback_engines="google,bing,duckduckgo",
      domain_filter="arxiv.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
