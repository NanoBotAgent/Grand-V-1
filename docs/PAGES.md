# GitHub Pages deployment

## What the workflow does

`.github/workflows/pages.yml` runs on every push to `main`:

1. Checks out the repository.
2. Enables Pages for the repository through the REST API, if that has not happened yet.
3. Configures Pages.
4. Downloads the pinned client release and verifies its SHA-256 checksum.
5. Runs `scripts/patch-client.py` to assemble `_site`.
6. Copies the static pages from `site/` over the assembled site.
7. Uploads `_site` as the Pages artifact and deploys it.

## Enabling Pages

The workflow creates the Pages site through the REST API, but that call needs a token that is
allowed to administer the repository. The workflow's own `GITHUB_TOKEN` cannot do it: the API
answers `403 Resource not accessible by integration` (run `49654298153`, commit `dac5c9e`). The
`pages: write` permission covers everything after the site exists, but not the creation of the site.

There are two ways to get the site created, and both need admin rights on the repository:

1. The repository settings. Open `Settings`, then `Pages`, then set `Build and deployment` to
   `Source: GitHub Actions`. That creates the site, the workflow picks it up on the next run and the
   API call then answers `409` with an existing site, which the workflow accepts.
2. A personal access token. Create one with the `repo` scope, store it as the repository secret
   `PAGES_TOKEN` and run the workflow again. The workflow then creates the site itself. A token in a
   secret is still a credential in the repository and has to be rotated afterwards.

The workflow writes the status code and the response body of the API call to the job summary and to
an error annotation, so a failing run states what the API answered instead of only going red.

## Action versions

| Action | Version |
| --- | --- |
| actions/checkout | v7 |
| actions/setup-node | v7 |
| actions/configure-pages | v6 |
| actions/upload-pages-artifact | v5 |
| actions/deploy-pages | v5 |

All of them run on Node 24.

## Pages limits

- Published site size: 1 GB. The assembled site is about 235 MiB, so there is room, but the game
  data does not belong here.
- Deployment timeout: 10 minutes. Downloading and patching the client takes well under a minute.
- Bandwidth: roughly 100 GB per month, soft limit.
- Pages serves static files only. There is no server side code, so there is no `/log` endpoint and
  the `fetch('/log')` in the client fails harmlessly with a 404.
- Pages sends no `Cross-Origin-Opener-Policy` and no `Cross-Origin-Embedder-Policy`. The vendored
  `coi-serviceworker.js` adds both headers and reloads the page once.

## Private repositories

Pages on a private repository needs a GitHub plan with Pages support. When the deployment is
rejected for that reason, mirror the repository to a public account. The site has no secrets in it,
the game data is hosted elsewhere and the visitor supplies the data base, so a public mirror works
without leaking anything.

## Patching the client

The upstream client assumes it runs at the root of a domain:

- the engine lives at `/b/<build id>`
- the title assets are loaded from `/b/<build id>/title/...`
- the game data is fetched from `<origin>/data/`

A Pages project site lives under `https://<owner>.github.io/<repo>/`, so the engine paths become
relative to the page and the data base becomes a setting the visitor controls. The order is:

1. `?data=<url>` in the address bar
2. the value saved on the setup page in `localStorage`
3. the `data/` folder next to the site

The patch script counts every pattern it replaces and aborts when a count does not match, so an
upstream release with different markup fails the build instead of shipping a broken page.

## Why the `.gz` files are skipped

The release contains a gzip twin of every engine file. They exist for hosts that can map a plain
file name to `Content-Encoding: gzip`. The client never requests them, and GitHub Pages has no such
mapping, so keeping them would double the artifact size for nothing.
