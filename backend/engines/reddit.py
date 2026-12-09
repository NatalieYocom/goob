import httpx

ENGINE_NAME = "reddit"
ENGINE_LABEL = "Reddit"
ALIASES = ["r"]

HEADERS = {"User-Agent": "python:goof-search:v1.0 (stateless metasearch)"}


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  url = "https://www.reddit.com/search.json"
  params = {"q": query, "limit": 6, "sort": "relevance", "raw_json": 1}
  r = await client.get(url, params=params, headers=HEADERS)
  r.raise_for_status()
  children = r.json().get("data", {}).get("children", [])

  results = []
  for child in children:
    post = child.get("data", {})
    permalink = post.get("permalink", "")
    if not permalink:
      continue

    selftext = (post.get("selftext") or "").strip().replace("\n", " ")
    subreddit = post.get("subreddit_name_prefixed", "")
    score = post.get("score", 0)
    comments = post.get("num_comments", 0)

    snippet = (
        selftext[:220] + ("..." if len(selftext) > 220 else "")
        if selftext
        else f"{subreddit} · {score:,} upvotes · {comments:,} comments"
    )

    results.append({
        "title": post.get("title", "Reddit Post"),
        "url": f"https://www.reddit.com{permalink}",
        "snippet": snippet,
        "source": ENGINE_NAME,
        "meta": {
            "subreddit": subreddit,
            "score": score,
            "comments": comments,
        },
    })

  return results
