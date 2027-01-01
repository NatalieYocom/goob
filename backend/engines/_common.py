import html
import re

import httpx

SEARXNG_URL = "http://searxng:8080/search"
USER_AGENT = "goof-search/1.0 (+https://github.com/NatalieYocom/goob)"
MAX_RESULTS = 6
DEFAULT_TIMEOUT = 2.5
DEFAULT_FALLBACKS = "google,bing,duckduckgo"

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def clean_text(text: str | None, max_len: int = 240) -> str:
  if not text:
    return ""
  cleaned = html.unescape(_TAG_RE.sub("", str(text)))
  cleaned = _WS_RE.sub(" ", cleaned).strip()
  if max_len and len(cleaned) > max_len:
    return cleaned[: max_len - 1].rstrip() + "…"
  return cleaned


def make_result(
    title: str,
    url: str,
    snippet: str = "",
    source: str = "",
    meta: dict | None = None,
) -> dict:
  return {
      "title": clean_text(title, max_len=160) or url,
      "url": url.strip(),
      "snippet": clean_text(snippet, max_len=240),
      "source": source,
      "meta": {k: v for k, v in (meta or {}).items() if v is not None and v != ""},
  }


def format_duration(seconds: int | float | None) -> str:
  if not seconds or seconds <= 0:
    return ""
  total = int(seconds)
  h, rem = divmod(total, 3600)
  m, s = divmod(rem, 60)
  if h:
    return f"{h}:{m:02d}:{s:02d}"
  return f"{m}:{s:02d}"


async def query_searxng(
    client: httpx.AsyncClient,
    query: str,
    engines: str,
    source: str,
    limit: int = MAX_RESULTS,
    domain_filter: str | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    meta_fn=None,
    fallback_snippet: str = "",
) -> list[dict]:
  r = await client.get(
      SEARXNG_URL,
      params={
          "q": query,
          "format": "json",
          "engines": engines,
          "language": "en",
      },
      timeout=timeout,
  )
  r.raise_for_status()
  items = r.json().get("results", [])

  results = []
  for item in items:
    url = (item.get("url") or "").strip()
    if not url:
      continue
    if domain_filter and domain_filter not in url.lower():
      continue
    meta = meta_fn(item, url) if meta_fn else {}
    snippet = item.get("content") or fallback_snippet
    results.append(
        make_result(
            title=item.get("title") or url,
            url=url,
            snippet=snippet,
            source=source,
            meta=meta,
        )
    )
    if len(results) >= limit:
      break
  return results


async def searxng_search(
    client: httpx.AsyncClient,
    query: str,
    engines: str,
    source: str,
    fallback_engines: str | None = DEFAULT_FALLBACKS,
    site: str | None = None,
    domain_filter: str | None = None,
    limit: int = MAX_RESULTS,
    meta_fn=None,
    fallback_snippet: str = "",
) -> list[dict]:
  q = f"site:{site} {query}" if site else query
  filt = domain_filter or (site.lower() if site else None)

  try:
    results = await query_searxng(
        client,
        q,
        engines,
        source,
        limit=limit,
        domain_filter=filt,
        meta_fn=meta_fn,
        fallback_snippet=fallback_snippet,
    )
    if results:
      return results
  except Exception:
    pass

  if fallback_engines and fallback_engines != engines:
    try:
      return await query_searxng(
          client,
          f"site:{site} {query}" if site else query,
          fallback_engines,
          source,
          limit=limit,
          domain_filter=filt,
          meta_fn=meta_fn,
          fallback_snippet=fallback_snippet,
      )
    except Exception:
      pass

  return []


async def safe_search(primary_fn, fallback_fn, client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    results = await primary_fn(client, query)
    if results:
      return results
  except Exception:
    pass
  try:
    return await fallback_fn(client, query)
  except Exception:
    return []


async def mediawiki_search(
    client: httpx.AsyncClient,
    query: str,
    domain: str,
    source: str,
    fallback_snippet: str = "Wiki article.",
) -> list[dict]:
  from urllib.parse import quote

  async def _api(cl: httpx.AsyncClient, q: str) -> list[dict]:
    r = await cl.get(
        f"https://{domain}/w/api.php",
        params={
            "action": "query",
            "list": "search",
            "srsearch": q,
            "srlimit": MAX_RESULTS,
            "utf8": 1,
            "format": "json",
        },
        headers={"User-Agent": USER_AGENT},
        timeout=2.5,
    )
    r.raise_for_status()

    results = []
    for item in r.json().get("query", {}).get("search", []):
      title = item.get("title") or ""
      if not title:
        continue
      results.append(
          make_result(
              title=title,
              url=f"https://{domain}/wiki/{quote(title.replace(' ', '_'))}",
              snippet=item.get("snippet") or fallback_snippet,
              source=source,
          )
      )
    return results

  async def _fb(cl: httpx.AsyncClient, q: str) -> list[dict]:
    return await searxng_search(
        cl,
        q,
        "google,bing,duckduckgo",
        source,
        fallback_engines=None,
        site=domain,
        fallback_snippet=fallback_snippet,
    )

  return await safe_search(_api, _fb, client, query)
