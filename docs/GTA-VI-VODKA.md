# GTA VI and VODKA

This repository targets GTA V through Grand-V. There is a second, different path that is worth
knowing about, because the assets for it are already online.

## The two projects

- **Grand-V** (`SebasKitten/Grand-V`) is a re-implementation of GTA V. It reads the original GTA V
  game files. The native launcher is in the repository, the web build is not.
- **VODKA** (`skuza-oss/vodka`) is a standalone Windows x64 fork of `larp`, an Xbox Series
  compatibility layer with a D3D12 backend and a Tauri launcher. It ships no game assets at all.

VODKA is not a browser port and it can not be deployed to GitHub Pages. It needs the GTA VI game
executable and the extracted game assets on a Windows machine.

## The asset package

The `GrandV-assets` package holds the GTA VI assets:

```
magnet: btih:60a2d95f23154e4f7c75a965307133c24d9c7178
name: GrandV-assets
```

A copy is also published as the public Hugging Face dataset `applepie69/no-copyright-game`:

- 109 files, about 208.51 GB
- one directory, `GTA6.Xbox.v1.0.2.1-CYBERLEEK`
- 62 files over 100 MB, stored with Git LFS
- the largest files are `levels.rpf` at about 72.6 GB, `audio.rpf` at about 27.2 GB and
  `story000.rpf` at about 19.1 GB
- no README and no manifest

## Why it does not help the GTA V site

- GitHub repositories have a 100 MB per file limit and a 1 GB repository limit, so 208 GB can not
  live there. GitHub Pages can publish at most 1 GB.
- The dataset has no `manifest.json`. The GTA V client reads the game data through that manifest,
  and the GTA VI asset layout is different anyway.
- The GTA V web client and VODKA speak different engines. The files are not interchangeable.

So the GTA V site still needs a data host with the GTA V data, and the GTA VI assets are a separate
track that needs a native runtime.

## If you want the GTA VI route

1. Use VODKA on Windows with the GTA VI executable and the extracted assets.
2. Keep the assets in a native asset store. Hugging Face with LFS works for storage, a local NVMe
   disk works better for load times.
3. Do not plan to stream it through Pages or through a browser.

## Why the assets are not in this repository

The asset package is original game content. It is not redistributed here, and the deployment does
not contain any of it. See `LEGAL.md`.
