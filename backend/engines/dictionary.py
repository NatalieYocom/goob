from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, make_result, safe_search, searxng_search

ENGINE_NAME = "dictionary"
ENGINE_LABEL = "Dictionary"
ENGINE_DOMAIN = "en.wiktionary.org"
CATEGORY = "Reference"
ALIASES = ["dict", "define"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  word = query.strip().split()[0]
  r = await client.get(
      f"https://api.dictionaryapi.dev/api/v2/entries/en/{quote(word)}",
      timeout=2.5,
  )
  r.raise_for_status()
  entries = r.json()
  if not isinstance(entries, list):
    return []

  results = []
  for entry in entries:
    headword = entry.get("word") or word
    phonetic = entry.get("phonetic") or ""
    src_url = (
        (entry.get("sourceUrls") or [None])[0]
        or f"https://en.wiktionary.org/wiki/{quote(headword)}"
    )
    for meaning in entry.get("meanings", []):
      pos = meaning.get("partOfSpeech") or ""
      defs = meaning.get("definitions", [])
      if not defs:
        continue
      first_def = defs[0].get("definition") or ""
      example = defs[0].get("example")
      snippet = f'{first_def} — "{example}"' if example else first_def
      results.append(
          make_result(
              title=f"{headword} ({pos})" if pos else headword,
              url=src_url,
              snippet=snippet,
              source=ENGINE_NAME,
              meta={"category": phonetic},
          )
      )
      if len(results) >= MAX_RESULTS:
        return results
  return results


async def _from_searxng(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client, query, "wiktionary", ENGINE_NAME, fallback_engines="google,bing"
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
