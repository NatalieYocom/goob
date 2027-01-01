# goob

Simple search engine multiplexer with **100** search engines powered by FastAPI, SearXNG, and zero-key public APIs.

## Run

```bash
docker compose up --build
```

Open `http://localhost:5500`.

## Usage

Type any query to search Google, Yandex, and Brave concurrently with global URL deduplication.
Prefix a query with `@engine` (or an alias) to search a specific source:

- **Web (9)**: `@bing` (`@b`), `@brave` (`@br`), `@duckduckgo` (`@ddg`), `@google` (`@g`), `@qwant` (`@qw`), `@startpage` (`@sp`), `@wiby` (`@wb`, `@smallweb`), `@yahoo` (`@yh`), `@yandex` (`@ydx`, `@ya`)
- **Reference (13)**: `@archive` (`@ia`, `@internetarchive`), `@dictionary` (`@dict`, `@define`), `@gutenberg` (`@gb`), `@openfoodfacts` (`@food`, `@off`), `@openlibrary` (`@ol`, `@books`), `@wikibooks` (`@wkb`), `@wikidata` (`@wd`), `@wikipedia` (`@wp`, `@wiki`), `@wikiquote` (`@wq`), `@wikisource` (`@ws`), `@wikiversity` (`@wku`), `@wikivoyage` (`@wv`, `@travel`), `@wiktionary` (`@wt`)
- **Dev (28)**: `@archwiki` (`@arch`, `@al`), `@aur` (`@yay`), `@caniuse` (`@ciu`), `@codeberg` (`@cb`), `@crates` (`@rs`, `@cargo`), `@devto` (`@dev`), `@dockerhub` (`@dh`, `@docker`), `@flathub` (`@flatpak`, `@fh`), `@github` (`@gh`, `@code`), `@gitlab` (`@gl`), `@go` (`@pkggo`, `@golang`), `@hackernews` (`@hn`), `@hex` (`@elixir`), `@huggingface` (`@hf`, `@models`), `@ietf` (`@rfc`, `@rfcs`), `@lobsters` (`@lb`), `@maven` (`@mvn`, `@java`), `@mdn` (`@docs`), `@npm` (`@node`), `@nuget` (`@ng`, `@dotnet`), `@nvd` (`@cve`, `@vuln`), `@packagist` (`@php`, `@composer`), `@pubdev` (`@dart`, `@flutter`), `@pypi` (`@pip`), `@repology` (`@rp`), `@rubygems` (`@gem`), `@stackexchange` (`@se`), `@stackoverflow` (`@so`, `@stack`)
- **Science (9)**: `@arxiv` (`@arx`, `@papers`), `@biorxiv` (`@bio`), `@crossref` (`@cr`, `@doi`), `@europepmc` (`@epmc`), `@nasa` (`@space`), `@openalex` (`@oa`, `@scholar`), `@pubmed` (`@pm`, `@med`), `@semanticscholar` (`@s2`), `@zenodo` (`@zn`)
- **Media (17)**: `@artinstitute` (`@aic`, `@art`), `@bandcamp` (`@bc`), `@commons` (`@wikimedia`, `@images`), `@dailymotion` (`@dm`), `@genius` (`@lyrics`), `@itunes` (`@applemusic`, `@podcasts`), `@musicbrainz` (`@mb`, `@music`), `@openverse` (`@ov`, `@cc`), `@peertube` (`@pt`), `@pinterest` (`@pin`), `@soundcloud` (`@sc`), `@spotify` (`@spf`), `@twitch` (`@tw`), `@unsplash` (`@uns`, `@photos`), `@vimeo` (`@vm`), `@wallhaven` (`@wh`, `@wallpapers`), `@youtube` (`@yt`, `@video`)
- **Social (7)**: `@bluesky` (`@bsky`), `@lemmy` (`@lm`), `@mastodon` (`@masto`), `@medium` (`@md`), `@quora` (`@qa`), `@reddit` (`@r`, `@re`), `@substack` (`@ss`)
- **News (5)**: `@apnews` (`@ap`), `@bbc` (`@bb`), `@news` (`@gn`, `@googlenews`), `@reuters` (`@reu`), `@wikinews` (`@wn`)
- **More (12)**: `@amazon` (`@amz`, `@shop`), `@cocktaildb` (`@cocktail`, `@drinks`), `@ebay` (`@eb`), `@goodreads` (`@gr`), `@imdb` (`@movies`), `@jikan` (`@anime`, `@mal`), `@mangadex` (`@manga`, `@mdx`), `@maps` (`@osm`, `@openstreetmap`), `@modrinth` (`@mc`, `@mods`), `@steam` (`@games`), `@themealdb` (`@recipe`, `@recipes`), `@tvmaze` (`@tv`)

Type `@settings` (or click **Settings**) to choose which engines appear in the **More ▾** dropdown (stored locally in a browser cookie). Unchecked engines remain searchable anytime via `@engine`.
Type `@stats` to view local browser-cookie search stats.

## Adding an Engine

Drop a `.py` file into `backend/engines/` exporting `ENGINE_NAME`, `ENGINE_LABEL`, `ENGINE_DOMAIN`, `CATEGORY`, `ALIASES`, and `async def search(client, query)`. Files starting with `_` (like `_common.py`) are ignored by auto-discovery.
