# Native launcher

The upstream Grand-V repository ships a native launcher, a small Rust program that starts a local
HTTP server, opens the game and can relay multiplayer traffic over a WebSocket. Its source is not
included here, because this repository only deploys the browser port.

## Why the launcher is not part of the Pages site

The launcher needs a local HTTP server with range support and an optional multiplayer relay
endpoint. GitHub Pages serves static files only, so neither the server nor the relay can run there.

The browser client already covers the same need for a single player: the deployed site serves the
engine and the client, and the visitor supplies the data host. The only thing the native launcher
adds is the multiplayer relay.

## Running it yourself

Use the upstream repository for the launcher itself:

```bash
git clone https://github.com/SebasKitten/Grand-V
cd Grand-V
cargo run --release
```

The launcher expects the game data on disk, in the layout that the engine expects, and it points a
browser at its own local server.

## Multiplayer

The relay is a separate small service that the launcher connects to over a WebSocket. The upstream
project documents the protocol in its README. A deployment of the relay is not part of this
repository.

## Relation to this site

The Pages site is the single player browser build. The launcher is the native build. Both read the
same data files, so a data host that works for one works for the other.
