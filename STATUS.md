# Status

Last update: 2026-12-15

## Goal

Play Grand-V in a browser on GitHub Pages, with the game data hosted separately because it does
not fit in a Pages artifact.

## Where things stand

Done:

- The site lives in the public fork `NanoBotAgent/Grand-V-1`, a fork of `SebasKitten/Grand-V`. The
  deployment URL is `https://nanobotagent.github.io/Grand-V-1/`. The private mirror
  `NanoBotAgent/grand-v` is kept as the workspace copy, but Pages on a private repository is not
  available on a free plan, so the deployment moved to the public fork.
- The upstream client release is pinned and verified:
  `v2026.11.05-rust-web`, archive SHA-256
  `cb193528af8fa4164131c49b8fdadd237a007fa4e1cb9badd224cc6c5dfb9cc1`. The release is MIT licensed.
- `scripts/patch-client.py` rewrites the client for a sub path deployment and makes the data base
  configurable. It fails loudly when an expected pattern is missing, so an upstream change can
  never silently produce a broken site.
- The site is assembled and measured at 234.8 MiB: the engine, the shaders and the title assets.
  The `.gz` twins of the engine files are skipped, they only exist for hosts that map them to
  `Content-Encoding: gzip`.
- Landing page, setup page and help page are written, with a dark slate and emerald style, and
  every navigation link points at a real page.
- The cross-origin isolation service worker is vendored, since Pages can not send COOP and COEP
  and the engine needs `SharedArrayBuffer`.
- The deployment workflow downloads, verifies, patches and deploys.
- The Pages site exists and the deployment is live at `https://nanobotagent.github.io/Grand-V-1/`.
  Run `49664847535` (commit `f8fdd662`) passed every step and deployed the site.
- The live site is verified: the landing page, the play page and the service worker return `200`,
  the engine is served as `application/wasm` with the full 95,868,954 bytes, the loader and the
  engine read the data manifest from the configurable data base, and no absolute `/b/<build id>`
  path is left in the runtime JavaScript.

Open:

- The game data is not hosted yet. It has to come from the user's own legally obtained copy of the
  game, about 21 GB, uploaded to a host that supports range requests.
- The browser has not been driven end to end yet, because there is no data host to point it at.
  The engine boot sequence, the shader loading and the range request handling are still unproven in
  a real browser.
- The native launcher of Grand-V is not included. The upstream repository ships a Rust launcher
  that needs a local HTTP server with range support and an optional multiplayer relay, so it
  cannot be served from Pages. `launcher/README.md` explains the situation.

## Facts that shaped the design

- The upstream client hard codes `/b/<build id>` for the engine and `<origin>/data/` for the
  game data. A Pages project site lives under a sub path, so the paths have to become relative
  and the data base has to become configurable.
- `applepie69/no-copyright-game` on Hugging Face holds GTA VI assets, about 208 GB, and has no
  `manifest.json`. The GTA V client can not read that dataset.
- The previous upstream data source, `alihammoud21/playgta5`, is gone. The data has to be supplied
  by the user.
- GitHub Pages sends no COOP or COEP headers. The engine needs `SharedArrayBuffer`, so a service
  worker has to add them.
- A public Hugging Face dataset works as a data host: the CDN answers range requests and sends
  `Access-Control-Allow-Origin: *`. A private dataset does not, because a browser can not sign in
  to it.

## What went wrong on the way

- `scripts/fetch-client.sh` wrote its progress messages to stdout. The workflow captures stdout and
  writes it to `GITHUB_ENV`, which only accepts `KEY=VALUE` lines, so GitHub rejected the whole
  file and the step failed. The progress now goes to stderr and only the release path stays on
  stdout.
- `POST /repos/NanoBotAgent/Grand-V-1/pages` with the workflow `GITHUB_TOKEN` is refused with
  `403 Resource not accessible by integration`. The site has to be created once by an admin through
  `Settings`, `Pages`, `Build and deployment`, `Source` to `GitHub Actions`, or with a personal
  access token with the `repo` scope stored as the `PAGES_TOKEN` repository secret. That happened
  on 2026-12-15 and the deployment works from there.
- The unauthenticated `GET /repos/<owner>/<repo>/pages` endpoint answers `404` even for
  repositories that have Pages enabled, so `has_pages` in the repository metadata is the signal to
  trust, not that endpoint.

## Next steps

1. Upload the data folder to a Hugging Face dataset with `scripts/hf_upload_data.py`, or point the
   setup page at a local server for a first test.
2. Open the setup page, enter the data base, test the connection and start the game.
3. Watch the console for the boot sequence and confirm that the shaders and the engine load.
4. Report the first problems, they are most likely in the data layout or in the range request
   handling of the host.
