import asyncio
import importlib
from pathlib import Path
import pkgutil
import random
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

BASE_DIR = Path(__file__).resolve().parent
QUOTES_FILE = BASE_DIR / "quotes.txt"

app = FastAPI(title="goof backend", docs_url=None, redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# --- Auto-Discover Engine Plugins ---
def load_engines() -> tuple[list, dict]:
  ordered_engines = []
  lookup = {}
  engines_pkg_path = BASE_DIR / "engines"

  for _, module_name, _ in sorted(
      pkgutil.iter_modules([str(engines_pkg_path)])
  ):
    if module_name.startswith("_"):
      continue
    module = importlib.import_module(f"engines.{module_name}")
    if hasattr(module, "ENGINE_NAME") and hasattr(module, "search"):
      ordered_engines.append(module)
      lookup[module.ENGINE_NAME.lower()] = module
      for alias in getattr(module, "ALIASES", []):
        lookup[alias.lower()] = module

  return ordered_engines, lookup


ENGINES_LIST, ENGINES_MAP = load_engines()


# --- URL Normalization for Deduplication ---
TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "ref",
    "ref_",
    "tag",
    "fbclid",
    "gclid",
}


def normalize_url(raw_url: str) -> str:
  try:
    parsed = urlparse(raw_url.strip())
    scheme = "https"
    netloc = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    clean_query = urlencode(
        [
            (k, v)
            for k, v in parse_qsl(parsed.query)
            if k.lower() not in TRACKING_PARAMS
        ],
        doseq=True,
    )
    return urlunparse((scheme, netloc, path, "", clean_query, ""))
  except Exception:
    return raw_url.strip().lower()


# --- Query Parser ---
def parse_query(raw_q: str) -> tuple[str, str]:
  match = re.match(r"^@([a-zA-Z0-9_-]+)\s+(.+)$", raw_q.strip())
  if match:
    return match.group(1).lower(), match.group(2).strip()
  return "all", raw_q.strip()


# --- Endpoints ---
@app.get("/api/quote")
async def get_quote():
  if not QUOTES_FILE.exists():
    return {"quote": "It's a potato. It tries its best."}

  lines = [
      line.strip()
      for line in QUOTES_FILE.read_text(encoding="utf-8").splitlines()
      if line.strip() and not line.strip().startswith("#")
  ]
  return {
      "quote": (
          random.choice(lines) if lines else "It's a potato. It tries its best."
      )
  }


@app.get("/api/engines")
async def list_engines():
  return {
      "engines": [
          {
              "name": eng.ENGINE_NAME,
              "label": getattr(eng, "ENGINE_LABEL", eng.ENGINE_NAME.title()),
              "aliases": getattr(eng, "ALIASES", []),
          }
          for eng in ENGINES_LIST
      ]
  }


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1, max_length=300)):
  target, clean_q = parse_query(q)

  # Select target engine(s)
  if target == "all":
    selected = ENGINES_LIST
  elif target in ENGINES_MAP:
    selected = [ENGINES_MAP[target]]
  else:
    # Unknown @tag falls back to searching all engines with the full string
    selected = ENGINES_LIST
    clean_q = q.strip()
    target = "all"

  async with httpx.AsyncClient(timeout=7.0, follow_redirects=True) as client:
    tasks = [eng.search(client, clean_q) for eng in selected]
    raw_batches = await asyncio.gather(*tasks, return_exceptions=True)

  # Separate results per engine while deduplicating URLs globally
  seen_urls = set()
  sections = []
  total_count = 0

  for eng, batch in zip(selected, raw_batches):
    if isinstance(batch, Exception) or not isinstance(batch, list):
      items = []
    else:
      items = []
      for item in batch:
        norm = normalize_url(item.get("url", ""))
        if norm and norm not in seen_urls:
          seen_urls.add(norm)
          items.append(item)

    total_count += len(items)
    sections.append({
        "engine": eng.ENGINE_NAME,
        "label": getattr(eng, "ENGINE_LABEL", eng.ENGINE_NAME.title()),
        "count": len(items),
        "results": items,
    })

  return {
      "query": clean_q,
      "target": target,
      "total_count": total_count,
      "sections": sections,
  }
