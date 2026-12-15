# Hosting the game data

The game data is about 21 GB. It does not fit in a GitHub Pages artifact, so it lives on a host
you control and the visitor points the client at it.

## Required layout

```
data/
  manifest.json
  bootset.json        (optional, speeds up the first load)
  bootset_low.json    (optional, low memory profile)
  common/...
  x64/...
```

`manifest.json` lists every file with its size:

```json
{"version": "1791169379-5814", "files": [["common/...rpf", 12345678], ...]}
```

The client reads the manifest, then requests the files it needs with range requests. Every path in
the manifest is resolved relative to the data base.

## Requirements for the host

- Range requests. The client sends `Range` headers and expects `206 Partial Content` with a
  `Content-Range` header. A host that ignores the range header and always sends the whole file
  still works, but the game then downloads gigabytes it does not need.
- CORS. The response needs `Access-Control-Allow-Origin: *` and the accepted methods and headers
  need to include `GET`, `POST` and `Range`.
- `Accept-Ranges: bytes` is worth sending, some clients check it.

The upstream release also exposes a `POST /data/batch` endpoint that answers many small reads in
one response. It is an optimisation. When it is missing, the client logs `prefetch failed` once and
falls back to individual range requests.

## Option 1: Hugging Face dataset

The easiest option that needs no server.

1. Create a dataset repository on Hugging Face.
2. Upload the contents of the data folder into it, with `scripts/hf_upload_data.py`:

```bash
HF_TOKEN=hf_xxx python3 scripts/hf_upload_data.py /path/to/data --repo <owner>/<dataset>
```

3. Use this as the data base:

```
https://huggingface.co/datasets/<owner>/<dataset>/resolve/main/
```

The CDN answers range requests and sends `Access-Control-Allow-Origin: *`, so nothing else has to
be configured. Query strings survive the redirect, so a version query can be used to bust caches.

The dataset has to be public. A browser can not sign in to a private dataset, and a token in the
page would leak it to every visitor.

## Option 2: Cloudflare R2 behind a Worker

Keeps the data private. The Worker serves the R2 objects with CORS and range support, and it can
require a shared secret. A secret in a header is not reachable from the browser, so it has to be
passed as a query parameter, which means the client needs a small change. A per visitor token that
the setup page asks for is the practical version of that.

## Option 3: your own machine

The upstream release ships `serve_local.py`. Put it next to the data folder, run it and use
`http://<lan-ip>:8000/data/` as the data base.

```bash
python3 serve_local.py --data-dir /path/to/data --port 8000
```

Fast and private, and it only works from your own network.

## The dataset that does not work

`applepie69/no-copyright-game` on Hugging Face holds about 208 GB of GTA VI assets and has no
`manifest.json`. The GTA V client can not read that dataset, the file layout and the engine are
different.

## Checklist before publishing

- `manifest.json` is present and parses as JSON.
- The version string matches the data folder.
- `curl -I <base>/manifest.json` returns `200` with CORS headers.
- `curl -H 'Range: bytes=0-1023' -i <base>/manifest.json` returns `206`.
- The bootset files exist when the manifest references them.
