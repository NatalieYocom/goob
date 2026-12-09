import httpx

ENGINE_NAME = "reddit"
ENGINE_LABEL = "Reddit"
ALIASES = ["r"]

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


async def _from_old_reddit(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://old.reddit.com/search.json",
      params={"q": query, "limit": 6, "sort": "relevance", "raw_json": 1},
      headers=BROWSER_HEADERS,
      timeout=1.8,
  )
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
        "meta": {"subreddit": subreddit, "score": score, "comments": comments},
    })
  return results


async def _from_pullpush(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://api.pullpush.io/reddit/search/submission/",
      params={"q": query, "size": 6, "sort": "desc", "sort_type": "score"},
      timeout=2.0,
  )
  r.raise_for_status()
  items = r.json().get("data", [])
  results = []
  for post in items:
    permalink = post.get("permalink", "")
    url = (
        f"https://www.reddit.com{permalink}"
        if permalink
        else post.get("full_link", "")
    )
    if not url:
      continue
    sub = f"r/{post.get('subreddit', '')}" if post.get("subreddit") else ""
    score = post.get("score", 0)
    comments = post.get("num_comments", 0)
    selftext = (post.get("selftext") or "").strip().replace("\n", " ")
    snippet = (
        selftext[:220] + ("..." if len(selftext) > 220 else "")
        if selftext and selftext not in ("[removed]", "[deleted]")
        else f"{sub} · {score:,} upvotes · {comments:,} comments"
    )
    results.append({
        "title": post.get("title", "Reddit Post"),
        "url": url,
        "snippet": snippet,
        "source": ENGINE_NAME,
        "meta": {"subreddit": sub, "score": score, "comments": comments},
    })
  return results


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    res = await _from_old_reddit(client, query)
    if res:
      return res
  except Exception:
    pass

  try:
    return await _from_pullpush(client, query)
  except Exception:
    return []
