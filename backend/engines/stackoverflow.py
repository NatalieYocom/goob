import html
import httpx

ENGINE_NAME = "stackoverflow"
ENGINE_LABEL = "Stack Overflow"
ALIASES = ["so", "stack"]

HEADERS = {"User-Agent": "goof-search/1.0"}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  url = "https://api.stackexchange.com/2.3/search/advanced"
  params = {
      "order": "desc",
      "sort": "relevance",
      "q": query,
      "site": "stackoverflow",
      "pagesize": 6,
  }
  r = await client.get(url, params=params, headers=HEADERS)
  r.raise_for_status()
  items = r.json().get("items", [])

  results = []
  for item in items:
    title = html.unescape(item.get("title", "Stack Overflow Question"))
    link = item.get("link", "")
    if not link:
      continue

    tags = ", ".join(item.get("tags", [])[:4])
    answered = "✓ Answered" if item.get("is_answered") else "Unanswered"
    answer_count = item.get("answer_count", 0)
    score = item.get("score", 0)

    snippet = f"{answered} ({answer_count} answers) · Tags: {tags}"

    results.append({
        "title": title,
        "url": link,
        "snippet": snippet,
        "source": ENGINE_NAME,
        "meta": {
            "score": score,
            "comments": answer_count,
        },
    })

  return results
