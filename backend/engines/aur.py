from urllib.parse import quote

import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "aur"
ENGINE_LABEL = "AUR"
ENGINE_DOMAIN = "aur.archlinux.org"
CATEGORY = "Dev"
ALIASES = ["yay"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      f"https://aur.archlinux.org/rpc/v5/search/{quote(query)}",
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  items = sorted(
      r.json().get("results", []),
      key=lambda x: x.get("NumVotes", 0),
      reverse=True,
  )[:MAX_RESULTS]

  results = []
  for pkg in items:
    name = pkg.get("Name") or ""
    if not name:
      continue
    version = pkg.get("Version") or ""
    results.append(
        make_result(
            title=f"{name} {version}".strip(),
            url=f"https://aur.archlinux.org/packages/{quote(name)}",
            snippet=pkg.get("Description") or "AUR package.",
            source=ENGINE_NAME,
            meta={
                "votes": pkg.get("NumVotes"),
                "author": pkg.get("Maintainer"),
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
      site="aur.archlinux.org",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
