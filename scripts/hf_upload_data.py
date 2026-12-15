#!/usr/bin/env python3
"""Upload the game data folder to a Hugging Face dataset repository.

The game data is roughly 21 GB and can not live in the GitHub Pages
artifact, so it is hosted separately. A public Hugging Face dataset works
well: the CDN answers range requests and sends permissive CORS headers,
which is exactly what the client needs.

The dataset must be public. A browser can not sign in to a private
dataset, and a token embedded in the page would leak to every visitor.

Usage:
    HF_TOKEN=hf_xxx python3 scripts/hf_upload_data.py data/ --repo applepie69/gta-v-data

Use --dry-run to list the files that would be uploaded without sending
anything.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def human(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TiB"


def collect(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="data folder to upload")
    parser.add_argument("--repo", required=True, help="target dataset repo, owner/name")
    parser.add_argument("--path-in-repo", default="", help="sub folder in the dataset (default: repo root)")
    parser.add_argument("--dry-run", action="store_true", help="only list what would be uploaded")
    parser.add_argument("--batch-size", type=int, default=8, help="files per upload batch")
    args = parser.parse_args()

    source = args.source.resolve()
    if not source.is_dir():
        print(f"hf_upload_data: not a directory: {source}", file=sys.stderr)
        return 1

    files = collect(source)
    total = sum(p.stat().st_size for p in files)
    print(f"hf_upload_data: {len(files)} files, {human(total)} from {source}")

    manifest = source / "manifest.json"
    if not manifest.is_file():
        print(
            "hf_upload_data: warning: manifest.json is missing from the source folder",
            file=sys.stderr,
        )

    if args.dry_run:
        for path in files[:50]:
            print(f"  {path.relative_to(source)}  {human(path.stat().st_size)}")
        if len(files) > 50:
            print(f"  ... and {len(files) - 50} more")
        return 0

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not token:
        print("hf_upload_data: HF_TOKEN is not set", file=sys.stderr)
        return 1

    try:
        from huggingface_hub import HfApi
    except ImportError:
        print(
            "hf_upload_data: huggingface_hub is not installed "
            "(pip install 'huggingface_hub[cli]')",
            file=sys.stderr,
        )
        return 1

    api = HfApi(token=token)
    api.create_repo(repo_id=args.repo, repo_type="dataset", exist_ok=True)

    ignore = [
        "*.part",
        "*.tmp",
        ".DS_Store",
        "__pycache__",
    ]

    api.upload_folder(
        repo_id=args.repo,
        repo_type="dataset",
        folder_path=str(source),
        path_in_repo=args.path_in_repo or None,
        ignore_patterns=ignore,
        batch_size=args.batch_size,
    )

    print(f"hf_upload_data: uploaded to https://huggingface.co/datasets/{args.repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
