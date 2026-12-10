import html
import httpx

ENGINE_NAME = "stackoverflow"
ENGINE_LABEL = "Stack Overflow"
ENGINE_DOMAIN = "stackoverflow.com"
ALIASES = ["so", "stack"]

STACKEXCHANGE_API = "https://api.stackexchange.com/2.3/search/advanced"
SEARXNG_URL = "http://searxng:8080/search"


async def _from_stackexchange(
    client: httpx.AsyncClient, query: str
) -> list[dict]:
  r = await client.get(
      STACKEXCHANGE_API,
      params={
          "order": "desc",
          "sort": "relevance",
          "q": query,
          "site": "stackoverflow",
          "pagesize": 6,
          "filter": "default",
      },
      timeout=1.5,
  )
  r.raise_for_status()
  items = r.json().get("items", [])

  results = []
  for item in items:
    url = item.get("link", "")
    if not url:
      continue

    title = html.unescape(item.get("title") or "Stack Overflow Question")
    score = item.get("score", 0)
    answers = item.get("answer_count", 0)
    answered = "✓ Answered" if item.get("is_answered") else "Unanswered"
    tags = ", ".join(item.get("tags", [])[:4])

    snippet_parts = [f"{score} votes", f"{answers} answers", answered]
    if tags:
      snippet_parts.append(f"[{tags}]")

    results.append({
        "title": title,
        "url": url,
        "snippet": " · ".join(snippet_parts),
        "source": ENGINE_NAME,
        "meta": {
            "score": score,
            "comments": answers,
        },
    })
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      SEARXNG_URL,
      params={
          "q": f"site:stackoverflow.com {query}",
          "format": "json",
          "engines": "google,brave,duckduckgo",
          "language": "en",
      },
      timeout=1.8,
  )
  r.raise_for_status()
  items = r.json().get("results", [])

  results = []
  for item in items:
    url = item.get("url", "")
    if "stackoverflow.com" not in url:
      continue
    results.append({
        "title": item.get("title") or "Stack Overflow Question",
        "url": url,
        "snippet": item.get("content") or "Stack Overflow Q&A.",
        "source": ENGINE_NAME,
        "meta": {},
    })
    if len(results) >= 6:
      break
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    results = await _from_stackexchange(client, query)
    if results:
      return results
  except Exception:
    pass

  try:
    return await _from_searxng(client, query)
  except Exception:
    return []