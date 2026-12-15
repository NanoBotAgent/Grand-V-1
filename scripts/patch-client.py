#!/usr/bin/env python3
"""Assemble a GitHub Pages site from the PlayGTA5 Rust Web client release.

The upstream client (caruno-git/playgta5-to-rust) assumes it is served from the
root of a domain:

  * the build directory is hard coded as '/b/<build id>'
  * the title assets are hard coded as '/b/<build id>/title/...'
  * the game data is hard coded as '<origin>/data/'

A GitHub Pages *project* site lives under a sub path
(https://<owner>.github.io/<repo>/), so the first two have to become relative
to the page and the data base has to become configurable: the game data is
around 21 GB and can not be part of the Pages artifact, so it is hosted
separately (a Hugging Face dataset, a Cloudflare R2 bucket behind a Worker, or
a local HTTP server) and the page asks the visitor where it lives.

Everything else is copied unchanged.  The script fails loudly when an expected
pattern is missing, so an upstream change can never silently produce a broken
site.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

BUILD_ID = "55f0736a75"
CLIENT_DIR = "mirror/playgta5.com"
BUILD_DIR = f"b/{BUILD_ID}"


class PatchError(RuntimeError):
    pass


def patch_text(text: str, pairs: list[tuple[str, str, int]], where: str) -> str:
    """Apply (old, new, expected_count) replacements, verifying each count."""
    for old, new, expected in pairs:
        found = text.count(old)
        if found != expected:
            raise PatchError(
                f"{where}: expected {expected} occurrence(s) of {old!r}, found {found}"
            )
        text = text.replace(old, new)
    return text


def patch_all(text: str, old: str, new: str, where: str, minimum: int = 1) -> str:
    found = text.count(old)
    if found < minimum:
        raise PatchError(f"{where}: expected at least {minimum} occurrence(s) of {old!r}, found {found}")
    return text.replace(old, new)


DATA_BASE_BLOCK = """// Data base: the game data (~21 GB) is not part of this site. It is hosted
// separately and the visitor points at it here: ?data=<url> wins, then the
// value saved on the setup page, then this site's own /data/ folder.
const DATA_BASE = (() => {
\tlet v = '';
\ttry { v = new URLSearchParams(location.search).get('data') || ''; } catch (e) { v = ''; }
\tif (!v) { try { v = localStorage.getItem('grandv.dataBase') || ''; } catch (e) { v = ''; } }
\tif (!v) v = new URL('../data/', location.href).href;
\treturn v.endsWith('/') ? v : v + '/';
})();
"""


def patch_page(source: Path, target: Path) -> None:
    text = source.read_text(encoding="utf-8")

    pairs = [
        (
            "<title>game</title>",
            "<title>Grand-V Web - PlayGTA5 Rust Web</title>",
            1,
        ),
        (
            '<head>\n<meta charset="utf-8">\n',
            '<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<script src="../coi-serviceworker.js"></script>\n',
            1,
        ),
        (
            "url('/b/55f0736a75/title/chalet.woff')",
            "url('../b/55f0736a75/title/chalet.woff')",
            1,
        ),
        (
            "url('/b/55f0736a75/title/spinner.png')",
            "url('../b/55f0736a75/title/spinner.png')",
            1,
        ),
        (
            'src="/b/55f0736a75/title/logo.png"',
            'src="../b/55f0736a75/title/logo.png"',
            1,
        ),
        (
            "'/b/55f0736a75/title/art/'",
            "'../b/55f0736a75/title/art/'",
            1,
        ),
        (
            "const BASE = '/b/55f0736a75'.charAt(0) === '_' ? '' : '/b/55f0736a75';",
            "const BASE = new URL('../b/55f0736a75', location.href).pathname;\n" + DATA_BASE_BLOCK.rstrip("\n"),
            1,
        ),
        (
            "base: BASE,",
            "base: BASE,\n\t\tdataBase: DATA_BASE,",
            1,
        ),
    ]

    text = patch_text(text, pairs, "client index.html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def patch_loader(source: Path, target: Path) -> None:
    text = source.read_text(encoding="utf-8")
    pairs = [
        # The io worker reads the data manifest and the game files from this
        # base. The page always sends the data base it picked (query string,
        # saved setting or the site's own /data/ folder); the fallback is the
        # upstream default, the data folder next to the page's origin.
        (
            "base: self.location.origin + '/data/',",
            "base: m.dataBase || self.location.origin + '/data/',",
            1,
        ),
        # The same base for the engine's own httpfs manifest fallback in
        # game.js (it reads Module["dataBase"]).
        (
            "canvas: m.canvas,",
            "canvas: m.canvas,\n\t\t\tdataBase: m.dataBase || self.location.origin + '/data/',",
            1,
        ),
    ]
    text = patch_text(text, pairs, "loader.js")
    target.write_text(text, encoding="utf-8")


def patch_game(source: Path, target: Path) -> None:
    """Make the engine's httpfs manifest fallback use the data base.

    game.js loads the file manifest of the data folder with a synchronous
    request when the engine asks for it. Upstream that is always
    <origin>/data/manifest.json, which is wrong when the data lives somewhere
    else (a Hugging Face dataset, an R2 bucket). The data base is passed to
    the engine module by loader.js as Module["dataBase"].
    """
    text = source.read_text(encoding="utf-8")
    pairs = [
        (
            'x.open("GET",self.location.origin+"/data/manifest.json",false)',
            'x.open("GET",(Module["dataBase"]||self.location.origin+"/data/")+"manifest.json",false)',
            1,
        ),
    ]
    text = patch_text(text, pairs, "game.js")
    target.write_text(text, encoding="utf-8")


def patch_support(source: Path, target: Path) -> None:
    for html in ("index.html", "overlay.html"):
        src = source / html
        if not src.exists():
            continue
        text = src.read_text(encoding="utf-8")
        text = patch_all(text, '"/__support/', '"./', f"support/{html}")
        if html == "index.html":
            text = patch_all(text, 'href="/?', 'href="../play/?', f"support/{html}")
            text = patch_all(text, 'href="/"', 'href="../play/"', f"support/{html}")
        (target / html).write_text(text, encoding="utf-8")

    for js in source.glob("*.js"):
        shutil.copy2(js, target / js.name)


def copy_build(source: Path, target: Path) -> None:
    """Copy the engine runtime. The .gz twins are skipped: they only exist so
    that a host can serve the plain names with Content-Encoding: gzip, and
    GitHub Pages has no such mapping."""
    for path in sorted(source.rglob("*")):
        if path.is_dir():
            continue
        if path.suffix == ".gz":
            continue
        rel = path.relative_to(source)
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-dir", required=True, type=Path)
    parser.add_argument("--site", required=True, type=Path)
    args = parser.parse_args()

    release = args.release_dir.resolve()
    site = args.site.resolve()

    client = release / CLIENT_DIR
    if not client.is_dir():
        raise PatchError(f"client directory not found: {client}")

    build_source = client / BUILD_DIR
    if not build_source.is_dir():
        raise PatchError(f"build directory not found: {build_source}")

    site.mkdir(parents=True, exist_ok=True)

    copy_build(build_source, site / BUILD_DIR)
    patch_page(client / "index.html", site / "play" / "index.html")
    patch_loader(build_source / "loader.js", site / BUILD_DIR / "loader.js")
    patch_game(build_source / "game.js", site / BUILD_DIR / "game.js")

    support_source = release / "support"
    if support_source.is_dir():
        support_target = site / "__support"
        support_target.mkdir(parents=True, exist_ok=True)
        patch_support(support_source, support_target)

    total = sum(p.stat().st_size for p in site.rglob("*") if p.is_file())
    print(f"site assembled at {site} ({total / 1024 / 1024:.1f} MiB)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PatchError as error:
        print(f"patch-client: {error}", file=sys.stderr)
        sys.exit(1)
