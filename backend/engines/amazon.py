from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlparse
import httpx

ENGINE_NAME = "amazon"
ENGINE_LABEL = "Amazon"
ALIASES = ["amz", "shop"]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Content-Type": "application/x-www-form-urlencoded",
}


class _DDGLiteParser(HTMLParser):

  def __init__(self):
    super().__init__()
    self.in_link = False
    self.in_snippet = False
    self.current_href = ""
    self.current_title = []
    self.current_snippet = []
    self.items = []

  def handle_starttag(self, tag, attrs):
    attr_dict = dict(attrs)
    cls = attr_dict.get("class", "")
    if tag == "a" and "result-link" in cls:
      self.in_link = True
      self.current_href = attr_dict.get("href", "")
      self.current_title = []
    elif tag == "td" and "result-snippet" in cls:
      self.in_snippet = True
      self.current_snippet = []

  def handle_endtag(self, tag):
    if tag == "a" and self.in_link:
      self.in_link = False
      title = "".join(self.current_title).strip()
      url = self._unwrap_url(self.current_href)
      if title and "amazon." in url:
        self.items.append({"title": title, "url": url, "snippet": ""})
    elif tag == "td" and self.in_snippet:
      self.in_snippet = False
      if self.items and not self.items[-1]["snippet"]:
        self.items[-1]["snippet"] = " ".join(
            "".join(self.current_snippet).split()
        )

  def handle_data(self, data):
    if self.in_link:
      self.current_title.append(data)
    elif self.in_snippet:
      self.current_snippet.append(data)

  @staticmethod
  def _unwrap_url(href: str) -> str:
    if "uddg=" in href:
      qs = parse_qs(urlparse(href).query)
      if "uddg" in qs:
        return unquote(qs["uddg"][0])
    return href


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    r = await client.post(
        "https://lite.duckduckgo.com/lite/",
        data={"q": f"site:amazon.com {query}"},
        headers=HEADERS,
        timeout=2.0,
    )
    r.raise_for_status()
    parser = _DDGLiteParser()
    parser.feed(r.text)

    results = []
    for item in parser.items[:6]:
      results.append({
          "title": item["title"],
          "url": item["url"],
          "snippet": item["snippet"] or "Amazon product listing.",
          "source": ENGINE_NAME,
          "meta": {"store": "Amazon"},
      })
    return results
  except Exception:
    return []
