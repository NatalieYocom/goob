import html
import re
import xml.etree.ElementTree as ET
import httpx

ENGINE_NAME = "reddit"
ENGINE_LABEL = "Reddit"
ALIASES = ["r"]

HEADERS = {"User-Agent": "goof-rss-reader/1.0"}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    r = await client.get(
        "https://www.reddit.com/search.rss",
        params={"q": query, "sort": "relevance", "limit": 6},
        headers=HEADERS,
        timeout=2.0,
    )
    r.raise_for_status()

    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(r.text)
    results = []

    for entry in root.findall("atom:entry", ns)[:6]:
      title_el = entry.find("atom:title", ns)
      link_el = entry.find("atom:link", ns)
      cat_el = entry.find("atom:category", ns)
      content_el = entry.find("atom:content", ns)

      title = title_el.text.strip() if title_el is not None else "Reddit Post"
      url = link_el.attrib.get("href", "") if link_el is not None else ""
      sub = cat_el.attrib.get("label", "") if cat_el is not None else ""

      raw_html = (
          content_el.text
          if content_el is not None and content_el.text
          else ""
      )
      clean_text = re.sub(r"<[^>]+>", " ", html.unescape(raw_html))
      clean_text = re.sub(r"\s+", " ", clean_text).strip()

      if url:
        results.append({
            "title": title,
            "url": url,
            "snippet": (
                clean_text[:200] if clean_text else f"Discussion in {sub}"
            ),
            "source": ENGINE_NAME,
            "meta": {"subreddit": sub},
        })
    return results
  except Exception:
    return []
