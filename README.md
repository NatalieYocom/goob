# goob

Simple search engine multiplexer with **130** search engines powered by FastAPI, SearXNG, and zero-key public APIs.

## Run

```bash
docker compose up --build
```

Open `http://localhost:5500`.

## Usage

Type any query to search Google, Yandex, and Brave concurrently with global URL deduplication.
Prefix a query with `@engine` (or an alias) to search a specific source:

- **Web (9)**: `@bing` (`@b`), `@brave` (`@br`), `@duckduckgo` (`@ddg`), `@google` (`@g`), `@qwant` (`@qw`), `@startpage` (`@sp`), `@wiby` (`@wb`, `@smallweb`), `@yahoo` (`@yh`), `@yandex` (`@ydx`, `@ya`)
- **Reference (16)**: `@archive` (`@ia`, `@internetarchive`), `@countries` (`@country`, `@geo`), `@dictionary` (`@dict`, `@define`), `@fandom` (`@fnd`), `@gutenberg` (`@gb`), `@openfoodfacts` (`@food`, `@off`), `@openlibrary` (`@ol`, `@books`), `@universities` (`@uni`, `@college`), `@wikibooks` (`@wkb`), `@wikidata` (`@wd`), `@wikipedia` (`@wp`, `@wiki`), `@wikiquote` (`@wq`), `@wikisource` (`@ws`), `@wikiversity` (`@wku`), `@wikivoyage` (`@wv`, `@travel`), `@wiktionary` (`@wt`)
- **Dev (38)**: `@ansible` (`@galaxy`), `@archwiki` (`@arch`, `@al`), `@aur` (`@yay`), `@brew` (`@homebrew`), `@caniuse` (`@ciu`), `@chocolatey` (`@choco`), `@codeberg` (`@cb`), `@crates` (`@rs`, `@cargo`), `@debian` (`@deb`), `@devto` (`@dev`), `@dockerhub` (`@dh`, `@docker`), `@flathub` (`@flatpak`, `@fh`), `@freebsd` (`@fbsd`), `@gentoo` (`@gw`), `@github` (`@gh`, `@code`), `@gitlab` (`@gl`), `@go` (`@pkggo`, `@golang`), `@hackernews` (`@hn`), `@hex` (`@elixir`), `@huggingface` (`@hf`, `@models`), `@ietf` (`@rfc`, `@rfcs`), `@lobsters` (`@lb`), `@maven` (`@mvn`, `@java`), `@mdn` (`@docs`), `@nix` (`@nixos`, `@nixpkgs`), `@npm` (`@node`), `@nuget` (`@ng`, `@dotnet`), `@nvd` (`@cve`, `@vuln`), `@packagist` (`@php`, `@composer`), `@pubdev` (`@dart`, `@flutter`), `@pypi` (`@pip`), `@repology` (`@rp`), `@rubygems` (`@gem`), `@sourcehut` (`@srht`), `@stackexchange` (`@se`), `@stackoverflow` (`@so`, `@stack`), `@terraform` (`@tf`), `@wordpress` (`@wporg`)
- **Science (12)**: `@arxiv` (`@arx`, `@papers`), `@biorxiv` (`@bio`), `@clinicaltrials` (`@trials`, `@ct`), `@crossref` (`@cr`, `@doi`), `@datacite` (`@dc`), `@europepmc` (`@epmc`), `@hal` (`@halfr`), `@nasa` (`@space`), `@openalex` (`@oa`, `@scholar`), `@pubmed` (`@pm`, `@med`), `@semanticscholar` (`@s2`), `@zenodo` (`@zn`)
- **Media (20)**: `@artinstitute` (`@aic`, `@art`), `@bandcamp` (`@bc`), `@commons` (`@wikimedia`, `@images`), `@dailymotion` (`@dm`), `@genius` (`@lyrics`), `@itunes` (`@applemusic`), `@musicbrainz` (`@mb`, `@music`), `@openverse` (`@ov`, `@cc`), `@peertube` (`@pt`), `@pexels` (`@px`), `@pinterest` (`@pin`), `@podcasts` (`@pod`, `@podcast`), `@radiobrowser` (`@radio`, `@rb`), `@soundcloud` (`@sc`), `@spotify` (`@spf`), `@twitch` (`@tw`), `@unsplash` (`@uns`, `@photos`), `@vimeo` (`@vm`), `@wallhaven` (`@wh`, `@wallpapers`), `@youtube` (`@yt`, `@video`)
- **Social (7)**: `@bluesky` (`@bsky`), `@lemmy` (`@lm`), `@mastodon` (`@masto`), `@medium` (`@md`), `@quora` (`@qa`), `@reddit` (`@r`, `@re`), `@substack` (`@ss`)
- **News (10)**: `@apnews` (`@ap`), `@arstechnica` (`@ars`), `@bbc` (`@bb`), `@guardian` (`@tgd`), `@news` (`@gn`, `@googlenews`), `@npr` (`@np`), `@reuters` (`@reu`), `@techcrunch` (`@tc`), `@theverge` (`@verge`), `@wikinews` (`@wn`)
- **More (18)**: `@amazon` (`@amz`, `@shop`), `@cocktaildb` (`@cocktail`, `@drinks`), `@ebay` (`@eb`), `@goodreads` (`@gr`), `@imdb` (`@movies`), `@itchio` (`@itch`), `@jikan` (`@anime`, `@mal`), `@letterboxd` (`@lbox`), `@mangadex` (`@manga`, `@mdx`), `@maps` (`@osm`, `@openstreetmap`), `@modrinth` (`@mc`, `@mods`), `@pcgamingwiki` (`@pcgw`), `@pokeapi` (`@pokemon`, `@poke`), `@scryfall` (`@mtg`, `@cards`), `@steam` (`@games`), `@themealdb` (`@recipe`, `@recipes`), `@tvmaze` (`@tv`), `@ygoprodeck` (`@ygo`, `@yugioh`)

Type `@settings` (or click **Settings**) to search and choose which engines appear in the **More ▾** dropdown (stored locally in a browser cookie). Unchecked engines remain searchable anytime via `@engine`.
Type `@stats` to view local browser-cookie search stats.

## Adding an Engine

Drop a `.py` file into `backend/engines/` exporting `ENGINE_NAME`, `ENGINE_LABEL`, `ENGINE_DOMAIN`, `CATEGORY`, `ALIASES`, and `async def search(client, query)`. Files starting with `_` (like `_common.py`) are ignored by auto-discovery.
