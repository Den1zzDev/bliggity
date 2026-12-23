#!/usr/bin/env bash
# Wrapper around scripts/build-packages.py that builds dist/bliggity if needed
# and packages Linux x86_64 releases (.tar.gz, .deb, .rpm, .pkg.tar.zst).
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
BIN="${ROOT}/dist/bliggity"

if [ ! -x "$BIN" ]; then
  "$ROOT/build.sh" "$BIN"
fi

exec python3 "$ROOT/scripts/build-packages.py" --root "$ROOT" --bin "$BIN" "$@"
