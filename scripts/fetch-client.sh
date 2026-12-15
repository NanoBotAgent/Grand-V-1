#!/usr/bin/env bash
# Download and verify the PlayGTA5 Rust Web client release.
#
# The release is pinned by URL and SHA-256 so the deployed site always
# contains the exact bytes that were reviewed. The upstream project is
# MIT licensed (Copyright (c) 2026 carunodev @stfu).
#
# Only the release directory goes to stdout: the workflow captures stdout and
# writes it to GITHUB_ENV, which accepts "KEY=VALUE" lines only. Progress goes
# to stderr instead.
#
# Usage: scripts/fetch-client.sh [target-dir]
#   target-dir   where the release is extracted (default: release)

set -euo pipefail

RELEASE_TAG="v2026.11.05-rust-web"
RELEASE_NAME="PlayGTA5-Rust-Web-2026.11.05"
RELEASE_URL="https://github.com/caruno-git/playgta5-to-rust/releases/download/${RELEASE_TAG}/${RELEASE_NAME}.tar.gz"
RELEASE_SHA256="cb193528af8fa4164131c49b8fdadd237a007fa4e1cb9badd224cc6c5dfb9cc1"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-${ROOT}/release}"
ARCHIVE="${ROOT}/release/${RELEASE_NAME}.tar.gz"

mkdir -p "${ROOT}/release" "${TARGET}"

if [ ! -f "${ARCHIVE}" ]; then
  echo "fetch-client: downloading ${RELEASE_URL}" >&2
  curl --fail --location --silent --show-error --retry 3 --retry-delay 2 \
    --output "${ARCHIVE}.part" "${RELEASE_URL}"
  mv "${ARCHIVE}.part" "${ARCHIVE}"
else
  echo "fetch-client: reusing cached ${ARCHIVE}" >&2
fi

if ! echo "${RELEASE_SHA256}  ${ARCHIVE}" | sha256sum --check --status; then
  echo "fetch-client: SHA-256 mismatch for ${ARCHIVE}" >&2
  echo "expected ${RELEASE_SHA256}" >&2
  sha256sum "${ARCHIVE}" >&2
  exit 1
fi
echo "fetch-client: sha256 ok" >&2

if [ ! -d "${TARGET}/${RELEASE_NAME}" ]; then
  echo "fetch-client: extracting" >&2
  tar -xzf "${ARCHIVE}" -C "${TARGET}"
fi

echo "${TARGET}/${RELEASE_NAME}"
