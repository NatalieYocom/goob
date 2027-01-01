import httpx

from ._common import MAX_RESULTS, USER_AGENT, format_duration, make_result, safe_search, searxng_search

ENGINE_NAME = "musicbrainz"
ENGINE_LABEL = "MusicBrainz"
ENGINE_DOMAIN = "musicbrainz.org"
CATEGORY = "Media"
ALIASES = ["mb", "music"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://musicbrainz.org/ws/2/recording/",
      params={"query": query, "fmt": "json", "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for rec in r.json().get("recordings", []):
    rid = rec.get("id") or ""
    if not rid:
      continue
    artists = ", ".join(
        ac.get("name", "") for ac in (rec.get("artist-credit") or []) if isinstance(ac, dict) and ac.get("name")
    )
    release = (rec.get("releases") or [{}])[0]
    album = release.get("title") or ""
    length_ms = rec.get("length")
    snippet = f"Album: {album}" if album else "Recording on MusicBrainz."
    results.append(
        make_result(
            title=rec.get("title") or rid,
            url=f"https://musicbrainz.org/recording/{rid}",
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "author": artists,
                "duration": format_duration(length_ms / 1000) if length_ms else None,
                "date": release.get("date"),
            },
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
      site="musicbrainz.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
