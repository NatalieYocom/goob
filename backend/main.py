import asyncio
from contextlib import asynccontextmanager
import importlib
from pathlib import Path
import pkgutil
import random
import re
import time
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

BASE_DIR = Path(__file__).resolve().parent
QUOTES_FILE = BASE_DIR / "quotes.txt"

PRIMARY_ENGINES = ["google", "yandex", "brave"]

ENGINE_TIMEOUT = 2.2  # Hard ceiling per engine so slow APIs never stall results
CACHE_TTL = 300  # 5-minute RAM-only cache (zero disk writes)
MAX_CACHE_ITEMS = 256


# --- Auto-Discover Engine Plugins Once at Startup ---
def load_engines() -> tuple[list, list, dict]:
  discovered = {}
  lookup = {}
  engines_pkg_path = BASE_DIR / "engines"

  for _, module_name, _ in sorted(
      pkgutil.iter_modules([str(engines_pkg_path)])
  ):
    if module_name.startswith("_"):
      continue
    module = importlib.import_module(f"engines.{module_name}")
    if hasattr(module, "ENGINE_NAME") and hasattr(module, "search"):
      name = module.ENGINE_NAME.lower()
      discovered[name] = module
      lookup[name] = module
      for alias in getattr(module, "ALIASES", []):
        lookup[alias.lower()] = module

  # 1. Hardcoded primary trio in exact order
  primary_list = [
      discovered[name] for name in PRIMARY_ENGINES if name in discovered
  ]

  # 2. All other engines ordered alphabetically for the "More" menu
  secondary_list = [
      discovered[name]
      for name in sorted(discovered.keys())
      if name not in PRIMARY_ENGINES
  ]

  return primary_list, primary_list + secondary_list, lookup


def load_quotes() -> list[str]:
  if not QUOTES_FILE.exists():
    return ["It's a potato. It tries its best."]
  lines = [
      line.strip()
      for line in QUOTES_FILE.read_text(encoding="utf-8").splitlines()
      if line.strip() and not line.strip().startswith("#")
  ]
  return lines or ["It's a potato. It tries its best."]


PRIMARY_LIST, ALL_ENGINES_LIST, ENGINES_MAP = load_engines()
QUOTES_LIST = load_quotes()
RAM_CACHE: dict[str, tuple[float, dict]] = {}


# --- Persistent HTTP Client Pool ---
@asynccontextmanager
async def lifespan(app: FastAPI):
  app.state.http = httpx.AsyncClient(
      timeout=httpx.Timeout(ENGINE_TIMEOUT, connect=1.2),
      follow_redirects=True,
      limits=httpx.Limits(max_connections=60, max_keepalive_connections=30),
  )
  yield
  await app.state.http.aclose()


app = FastAPI(
    title="goof backend", docs_url=None, redoc_url=None, lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# --- URL Normalization for Deduplication ---
TRACKING_PARAMS = frozenset({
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
})


def normalize_url(raw_url: str) -> str:
  try:
    parsed = urlparse(raw_url.strip())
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
    return urlunparse(("https", netloc, path, "", clean_query, ""))
  except Exception:
    return raw_url.strip().lower()


# --- Query Parser ---
QUERY_RE = re.compile(r"^@([a-zA-Z0-9_-]+)\s+(.+)$")


def parse_query(raw_q: str) -> tuple[str, str]:
  match = QUERY_RE.match(raw_q.strip())
  if match:
    return match.group(1).lower(), match.group(2).strip()
  return "all", raw_q.strip()

def _engine_domain(eng) -> str:
  return getattr(eng, "ENGINE_DOMAIN", f"{eng.ENGINE_NAME.lower()}.com")

# --- Bounded Engine Runner ---
async def run_engine(eng, client: httpx.AsyncClient, query: str) -> list[dict]:
  try:
    res = await asyncio.wait_for(
        eng.search(client, query), timeout=ENGINE_TIMEOUT
    )
    return res if isinstance(res, list) else []
  except Exception:
    return []


# --- Endpoints ---
@app.get("/api/quote")
async def get_quote():
  return {"quote": random.choice(QUOTES_LIST)}


@app.get("/api/engines")
async def list_engines():
  return {
      "engines": [
          {
              "name": eng.ENGINE_NAME,
              "label": getattr(eng, "ENGINE_LABEL", eng.ENGINE_NAME.title()),
              "aliases": getattr(eng, "ALIASES", []),
              "domain": _engine_domain(eng),
              "include_in_all": eng.ENGINE_NAME.lower() in PRIMARY_ENGINES,
          }
          for eng in ALL_ENGINES_LIST
      ]
  }


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1, max_length=300)):
  target, clean_q = parse_query(q)

  if target == "all":
    selected = PRIMARY_LIST
  elif target in ENGINES_MAP:
    selected = [ENGINES_MAP[target]]
    target = ENGINES_MAP[target].ENGINE_NAME.lower()
  else:
    selected = PRIMARY_LIST
    clean_q = q.strip()
    target = "all"

  # Return immediately if cached in RAM
  cache_key = f"{target}:{clean_q.lower()}"
  now = time.monotonic()
  cached = RAM_CACHE.get(cache_key)
  if cached and now < cached[0]:
    return cached[1]

  # Run all selected engines concurrently with a hard per-engine timeout
  client = app.state.http
  raw_batches = await asyncio.gather(
      *(run_engine(eng, client, clean_q) for eng in selected)
  )

  # Separate results per engine while deduplicating URLs globally
  seen_urls = set()
  sections = []
  total_count = 0

  for eng, batch in zip(selected, raw_batches):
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
        "domain": _engine_domain(eng),
        "count": len(items),
        "results": items,
    })

  payload = {
      "query": clean_q,
      "target": target,
      "total_count": total_count,
      "sections": sections,
  }

  # Evict oldest entry if cache is full, then store in RAM
  if len(RAM_CACHE) >= MAX_CACHE_ITEMS:
    oldest_key = next(iter(RAM_CACHE))
    del RAM_CACHE[oldest_key]
  RAM_CACHE[cache_key] = (now + CACHE_TTL, payload)

  return payload
