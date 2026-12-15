# Grand-V Web

A browser port of Grand-V, the open source GTA V re-implementation, published as a static site
on GitHub Pages.

This repository is a fork of [SebasKitten/Grand-V](https://github.com/SebasKitten/Grand-V). The
native launcher of the upstream project is kept as it is, the browser port is added on top of it.

The site contains the compiled engine, the browser client and a small landing page with a setup
screen where the visitor points the game at their own data host. The game data itself is about
21 GB, so it is not part of the deployment. You bring the data and you run the host.

## What is in here

```
site/                 landing page, setup page, help page, cross-origin isolation worker
scripts/patch-client.py  rewrites the upstream client so it works under a sub path
scripts/fetch-client.sh  downloads and verifies the pinned upstream release
scripts/hf_upload_data.py  uploads a data folder to a Hugging Face dataset
docs/                 deeper notes, see below
launcher/             notes about the native launcher, no code
```

The client and the engine are not committed here. The workflow downloads a pinned release of
[caruno-git/playgta5-to-rust](https://github.com/caruno-git/playgta5-to-rust), verifies its
SHA-256 checksum and patches it into the site. That keeps the repository small and makes every
deployment reproducible.

## Running it locally

```bash
scripts/fetch-client.sh
python3 scripts/patch-client.py --release-dir release/PlayGTA5-Rust-Web-2026.11.05 --site _site
cp -R site/. _site/
python3 -m http.server --directory _site 8000
```

The page needs a secure context for the cross-origin isolation service worker, so `localhost` works
but a plain LAN IP does not. Use a tunnel or a real host when testing from another machine.

## Deploying

Push to `main`. The workflow in `.github/workflows/pages.yml` builds the site and deploys it to
`https://nanobotagent.github.io/Grand-V-1/`.

The deployment needs a public repository. Pages on a private repository needs a GitHub plan with
Pages support, so the first attempt in the private mirror `NanoBotAgent/grand-v` was rejected and
the work moved to this public fork.

The Pages site has to exist before anything can be deployed to it, and creating it needs an admin.
Set `Settings`, `Pages`, `Build and deployment`, `Source` to `GitHub Actions` once, see
`docs/PAGES.md` for the details and for the alternative with a personal access token. That step is
done for this repository, so a push to `main` is enough to deploy.

## Hosting the game data

The data folder has to look like this:

```
data/
  manifest.json
  bootset.json        (optional, speeds up the first load)
  common/...
  x64/...
```

The host must answer range requests with `206 Partial Content` and send CORS headers. The upstream
release ships `serve_local.py` for a quick local test, and `scripts/hf_upload_data.py` uploads a
folder to a Hugging Face dataset, which is the easiest option that needs no server.

Read `docs/DATA.md` for the full description and the other hosting options.

## Legal

This project is not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. It is a
technical port. You need your own legally obtained copy of the game, and no game content is
published by this repository or by the deployed site. See `docs/LEGAL.md`.
