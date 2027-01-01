import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "stackoverflow"
ENGINE_LABEL = "Stack Overflow"
ENGINE_DOMAIN = "stackoverflow.com"
CATEGORY = "Dev"
ALIASES = ["so", "stack"]

STACKEXCHANGE_API = "https://api.stackexchange.com/2.3/search/advanced"


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      STACKEXCHANGE_API,
      params={
          "order": "desc",
          "sort": "relevance",
          "q": query,
          "site": "stackoverflow",
          "pagesize": MAX_RESULTS,
          "filter": "default",
      },
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for item in r.json().get("items", []):
    url = item.get("link", "")
    if not url:
      continue
    answered = "✓ Answered" if item.get("is_answered") else "Unanswered"
    tags = ", ".join(item.get("tags", [])[:4])
    snippet = f"{answered} · [{tags}]" if tags else answered
    results.append(
        make_result(
            title=item.get("title") or "Stack Overflow Question",
            url=url,
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "votes": item.get("score", 0),
                "answers": item.get("answer_count", 0),
            },
        )
    )
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,brave,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="stackoverflow.com",
      fallback_snippet="Stack Overflow Q&A.",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
