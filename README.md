# goob

Simple search engine multiplexer powered by FastAPI, SearXNG, and zero-key public APIs.

## Run

```bash
docker compose up --build
```

Open `http://localhost:5500`.

## Usage

Type any query to search Google, Yandex, and Brave concurrently with global URL deduplication.
Prefix a query with `@engine` (or an alias) to search a specific source:

- **Web**: `@google` (`@g`), `@yandex` (`@ydx`, `@ya`), `@brave` (`@br`), `@duckduckgo` (`@ddg`), `@bing` (`@b`), `@qwant` (`@qw`), `@startpage` (`@sp`), `@yahoo` (`@yh`), `@wiby` (`@wb`)
- **Reference**: `@wikipedia` (`@wp`, `@wiki`), `@wiktionary` (`@wt`), `@wikidata` (`@wd`), `@dictionary` (`@dict`, `@define`), `@archive` (`@ia`), `@openlibrary` (`@ol`, `@books`), `@gutenberg` (`@gb`)
- **Dev**: `@github` (`@gh`, `@code`), `@stackoverflow` (`@so`, `@stack`), `@stackexchange` (`@se`), `@hackernews` (`@hn`), `@mdn` (`@docs`), `@npm` (`@node`), `@pypi` (`@pip`), `@crates` (`@rs`, `@cargo`), `@dockerhub` (`@dh`, `@docker`), `@gitlab` (`@gl`), `@codeberg` (`@cb`), `@archwiki` (`@arch`, `@al`), `@huggingface` (`@hf`, `@models`), `@rubygems` (`@gem`), `@packagist` (`@php`, `@composer`), `@go` (`@golang`), `@devto` (`@dev`), `@lobsters` (`@lb`)
- **Science**: `@arxiv` (`@arx`, `@papers`), `@pubmed` (`@pm`, `@med`), `@openalex` (`@oa`, `@scholar`), `@crossref` (`@cr`, `@doi`), `@semanticscholar` (`@s2`), `@nasa` (`@space`)
- **Media**: `@youtube` (`@yt`, `@video`), `@vimeo` (`@vm`), `@dailymotion` (`@dm`), `@peertube` (`@pt`), `@soundcloud` (`@sc`), `@bandcamp` (`@bc`), `@musicbrainz` (`@mb`, `@music`), `@itunes` (`@applemusic`, `@podcasts`), `@genius` (`@lyrics`), `@commons` (`@wikimedia`, `@images`), `@wallhaven` (`@wh`, `@wallpapers`), `@twitch` (`@tw`), `@spotify` (`@spf`), `@pinterest` (`@pin`)
- **Social**: `@reddit` (`@r`, `@re`), `@lemmy` (`@lm`), `@mastodon` (`@masto`), `@bluesky` (`@bsky`), `@quora` (`@qa`), `@substack` (`@ss`), `@medium` (`@md`)
- **News & More**: `@news` (`@gn`), `@maps` (`@osm`), `@amazon` (`@amz`, `@shop`), `@ebay` (`@eb`), `@imdb` (`@movies`), `@tvmaze` (`@tv`), `@steam` (`@games`)

Type `@settings` (or click **Settings**) to choose which engines appear in the **More ▾** dropdown (stored locally in a browser cookie). Unchecked engines remain searchable anytime via `@engine`.
Type `@stats` to view local browser-cookie search stats.

## Adding an Engine

Drop a `.py` file into `backend/engines/` exporting `ENGINE_NAME`, `ENGINE_LABEL`, `ENGINE_DOMAIN`, `CATEGORY`, `ALIASES`, and `async def search(client, query)`. Files starting with `_` (like `_common.py`) are ignored by auto-discovery.
