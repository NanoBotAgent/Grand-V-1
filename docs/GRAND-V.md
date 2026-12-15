# Grand-V

Grand-V is a free and open source re-implementation of GTA V. It reads the original game files and
runs them in a modified RAGE engine. The project is not a port of the original game in the sense of
shipping the game: it is the engine plus a data reader, and it needs the original data to run.

## The two halves

The native launcher, in the upstream repository, is a small Rust program. It starts a local HTTP
server, opens a browser or a native window and serves the game files with range support. It also
offers an optional multiplayer relay over a WebSocket, which is what the online mode uses.

The browser client, in `caruno-git/playgta5-to-rust`, is the same engine compiled to WebAssembly with
a WebGPU renderer, plus the JavaScript runtime that fetches and caches the game data. It is the
part that can run on GitHub Pages.

## The assets

The engine is not free to redistribute by itself. The upstream project ships a separate package,
`GrandV-assets`, that contains the original game files. It is distributed as a magnet link, and it
is not part of any GitHub repository because of the file size and because of the game content.

## What this repository does

This repository takes the browser client, patches it so it works under a Pages sub path, and deploys
it. It does not contain the game data and it does not contain the original assets.

## The build

The upstream client is built with Rust and compiled to WebAssembly with a memory64 target, which is
why it needs `SharedArrayBuffer` and therefore cross-origin isolation. The published release is a
tarball with the client directory, the engine runtime, the support tools and a checksum file.

The build id in the pinned release is `55f0736a75`. The runtime contains:

```
game.wasm          the engine, about 96 MB
game.js            engine glue
loader.js          resource loader and cache
io_worker.js       file access worker, does the range requests
wgpu_worker.js     WebGPU renderer worker
audio-worklet.js   audio processing
shaders/           about 156 MB of compiled shaders
title/             the loading screen assets
```

## Engine arguments

The engine is launched with `-rootdir=/game/`, which means the data host has to expose the data
folder as `game`. The manifest, the bootset and the game files are then addressed relative to that
root.

## Performance

The engine wants a modern browser with WebGPU, a discrete GPU and plenty of memory. A first start
downloads several hundred megabytes. The client caches read blocks in the browser storage, so later
starts are much faster.

Useful flags are documented on the help page of the deployed site.
