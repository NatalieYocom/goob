import httpx

from ._common import MAX_RESULTS, USER_AGENT, make_result, safe_search, searxng_search

ENGINE_NAME = "huggingface"
ENGINE_LABEL = "Hugging Face"
ENGINE_DOMAIN = "huggingface.co"
CATEGORY = "Dev"
ALIASES = ["hf", "models"]


async def _from_api(client: httpx.AsyncClient, query: str) -> list[dict]:
  r = await client.get(
      "https://huggingface.co/api/models",
      params={"search": query, "sort": "downloads", "direction": -1, "limit": MAX_RESULTS},
      headers={"User-Agent": USER_AGENT},
      timeout=2.5,
  )
  r.raise_for_status()

  results = []
  for model in r.json():
    model_id = model.get("id") or model.get("modelId") or ""
    if not model_id:
      continue
    task = model.get("pipeline_tag") or ""
    tags = ", ".join((model.get("tags") or [])[:4])
    snippet = f"Task: {task}" if task else (tags or "Model on Hugging Face.")
    results.append(
        make_result(
            title=model_id,
            url=f"https://huggingface.co/{model_id}",
            snippet=snippet,
            source=ENGINE_NAME,
            meta={
                "downloads": model.get("downloads"),
                "stars": model.get("likes"),
                "category": task or None,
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
      site="huggingface.co",
  )


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await safe_search(_from_api, _from_searxng, client, query)
