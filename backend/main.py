import asyncio
import importlib.util
from pathlib import Path
import random
import re
from urllib.parse import urlparse, urlunparse

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="goof")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Hardcoded core trio that runs on every general search in exact display order
PRIMARY_ENGINES = ["google", "yandex", "brave"]

ENGINES_DIR = Path(__file__).parent / "engines"
engines: dict[str, dict] = {}
alias_map: dict[str, str] = {}
http_client: httpx.AsyncClient | None = None

DEFAULT_QUOTES = [
    "baked, boiled, or mashed — never tracked.",
    "zero cookies on the server. all starch in the browser.",
    "a humble tuber indexing the web.",
    "no telemetry. just potatoes.",
    "tip: prefix with @gh, @yt, @r, or @so for direct hits.",
    "stateless by design. crispy by nature.",
]


def _load_quotes() -> list[str]:
  try:
    quotes_mod = importlib.import_module("quotes")
    loaded = getattr(quotes_mod, "QUOTES", None)
    if loaded and isinstance(loaded, list):
      return loaded
  except Exception:
    pass
  return DEFAULT_QUOTES


QUOTES = _load_quotes()


def _discover_engines() -> None:
  engines.clear()
  alias_map.clear()

  if not ENGINES_DIR.exists():
    return

  for path in sorted(ENGINES_DIR.glob("*.py")):
    if path.name.startswith("_"):
      continue
    module_name = f"engines.{path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if not spec or not spec.loader:
      continue
    mod = importlib.util.module_from_spec(spec)
    try:
      spec.loader.exec_module(mod)
    except Exception as exc:
      print(f"[goof] Failed loading engine {path.name}: {exc}")
      continue

    name = getattr(mod, "ENGINE_NAME", None)
    search_fn = getattr(mod, "search", None)
    if not name or not callable(search_fn):
      continue

    name = name.lower().strip()
    label = getattr(mod, "ENGINE_LABEL", name.title())
    aliases = [
        a.lower().strip() for a in getattr(mod, "ALIASES", []) if a.strip()
    ]

    engines[name] = {
        "name": name,
        "label": label,
        "aliases": aliases,
        "search": search_fn,
    }

    alias_map[name] = name
    for alias in aliases:
      alias_map[alias] = name


def get_ordered_engines() -> list[dict]:
  ordered = []
  # 1. Primary trio first in exact order
  for name in PRIMARY_ENGINES:
    if name in engines:
      e = engines[name]
      ordered.append({
          "name": e["name"],
          "label": e["label"],
          "aliases": e["aliases"],
          "include_in_all": True,
      })

  # 2. All other plugins go into the "More ▾" menu alphabetically
  for name in sorted(engines.keys()):
    if name not in PRIMARY_ENGINES:
      e = engines[name]
      ordered.append({
          "name": e["name"],
          "label": e["label"],
          "aliases": e["aliases"],
          "include_in_all": False,
      })
  return ordered


def _parse_query(raw_q: str, explicit_engine: str | None) -> tuple[str, str]:
  q = (raw_q or "").strip()
  target = (explicit_engine or "").strip().lower()
  if target in alias_map:
    target = alias_map[target]

  # Support @shortcut or @@shortcut anywhere in the query (e.g., "@gh fastapi" or "fastapi @gh")
  tokens = q.split()
  cleaned_tokens = []
  for tok in tokens:
    if tok.startswith("@"):
      candidate = tok.lstrip("@").lower()
      if candidate in alias_map and not target:
        target = alias_map[candidate]
        continue
    cleaned_tokens.append(tok)

  cleaned_q = " ".join(cleaned_tokens).strip()
  return cleaned_q, target


def _normalize_url(url: str) -> str:
  try:
    p = urlparse(url.strip())
    scheme = p.scheme.lower() or "https"
    netloc = p.netloc.lower()
    if netloc.startswith("www."):
      netloc = netloc[4:]
    path = p.path.rstrip("/") or "/"
    return urlunparse((scheme, netloc, path, "", p.query, ""))
  except Exception:
    return url.strip().lower()


async def _run_engine(engine: dict, query: str) -> tuple[str, list[dict]]:
  assert http_client is not None
  try:
    items = await asyncio.wait_for(
        engine["search"](http_client, query), timeout=2.5
    )
    return engine["name"], items or []
  except Exception:
    return engine["name"], []


@app.on_event("startup")
async def on_startup() -> None:
  global http_client
  _discover_engines()
  limits = httpx.Limits(max_connections=100, max_keepalive_connections=30)
  http_client = httpx.AsyncClient(limits=limits, follow_redirects=True)


@app.on_event("shutdown")
async def on_shutdown() -> None:
  if http_client:
    await http_client.aclose()


@app.get("/api/quote")
async def get_quote() -> dict:
  return {"quote": random.choice(QUOTES)}


@app.get("/api/engines")
async def list_engines() -> dict:
  return {"engines": get_ordered_engines()}


@app.get("/api/search")
async def search(
    q: str = Query("", max_length=300),
    engine: str = Query("", max_length=50),
) -> dict:
  cleaned_q, target_engine = _parse_query(q, engine)
  ordered_meta = get_ordered_engines()

  if not cleaned_q:
    return {
        "query": "",
        "active_engine": target_engine,
        "engines": ordered_meta,
        "sections": [],
        "total": 0,
    }

  if target_engine and target_engine in engines:
    selected = [engines[target_engine]]
  else:
    target_engine = ""
    selected = [engines[name] for name in PRIMARY_ENGINES if name in engines]

  tasks = [_run_engine(eng, cleaned_q) for eng in selected]
  raw_results = await asyncio.gather(*tasks)

  # Map results by engine name so section order always stays Google -> Yandex -> Brave
  results_by_name = dict(raw_results)
  seen_urls: set[str] = set()
  sections = []
  total_count = 0

  for eng in selected:
    name = eng["name"]
    deduped_items = []
    for item in results_by_name.get(name, []):
      url = item.get("url", "")
      if not url:
        continue
      norm = _normalize_url(url)
      if norm in seen_urls:
        continue
      seen_urls.add(norm)
      deduped_items.append(item)

    if deduped_items or target_engine:
      sections.append({
          "engine": name,
          "label": eng["label"],
          "results": deduped_items,
      })
      total_count += len(deduped_items)

  return {
      "query": cleaned_q,
      "active_engine": target_engine,
      "engines": ordered_meta,
      "sections": sections,
      "total": total_count,
  }
