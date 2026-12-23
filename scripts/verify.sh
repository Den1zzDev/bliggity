#!/usr/bin/env bash
# Verification gate for bliggity: required files, check, lint, test, static build, and CLI smoke tests.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

echo "[1/7] Checking required files and vendor licenses..."
for f in \
  package.blood package.lock build.sh LICENSE NOTICE ORIGINS.md THIRD_PARTY_LICENSES.md \
  README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md AGENTS.md \
  vendor/bit/LICENSE vendor/bit/THIRD-PARTY.md \
  vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/lgpl-2.1.txt \
  vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
  vendor/bh/LICENSE vendor/bh/json.blood \
  vendor/ziggity/LICENSE \
  docs/ARCHITECTURE.md docs/comparison.md docs/features.md docs/keybindings.md docs/configuration.md \
  docs/bench/README.md docs/bench/results.json \
  packaging/man/bliggity.1 packaging/arch/PKGBUILD \
  packaging/debian/control packaging/debian/copyright packaging/debian/changelog \
  packaging/rpm/bliggity.spec \
  scripts/install.sh scripts/build-packages.sh scripts/build-packages.py; do
  if [ ! -s "$f" ]; then
    echo "missing or empty required file: $f" >&2
    exit 1
  fi
done
echo "ok: required files present"

echo "[2/7] Running blood check..."
blood check

echo "[3/7] Running blood lint src/..."
lint_out=$(blood lint src/ 2>&1 || true)
echo "$lint_out"
if echo "$lint_out" | grep -qE '^src/.*: error'; then
  echo "blood lint reported errors in src/" >&2
  exit 1
fi

echo "[4/7] Running blood test..."
blood test

echo "[5/7] Building static musl binary..."
./build.sh

echo "[6/7] Checking static binary linkage..."
ldd_out=$(ldd dist/bliggity 2>&1 || true)
echo "ldd: $ldd_out"
if echo "$ldd_out" | grep -q '=>'; then
  echo "expected static binary with no dynamic libraries" >&2
  exit 1
fi

echo "[7/7] Running CLI smoke tests..."
ver=$(./dist/bliggity --version)
echo "version: $ver"
echo "$ver" | grep -q '^bliggity '
./dist/bliggity --help | grep -q 'bliggity'
empty_dir=$(mktemp -d)
trap 'rm -rf "$empty_dir"' EXIT
set +e
./dist/bliggity --bogus >/dev/null 2>&1
rc_bogus=$?
(cd "$empty_dir" && "$ROOT/dist/bliggity" >/dev/null 2>&1)
rc_norepo=$?
set -e
if [ "$rc_bogus" -ne 2 ]; then
  echo "expected exit 2 for unknown flag, got $rc_bogus" >&2
  exit 1
fi
if [ "$rc_norepo" -ne 1 ]; then
  echo "expected exit 1 outside git repo, got $rc_norepo" >&2
  exit 1
fi

echo "PASS: all verification checks succeeded ($(stat -c%s dist/bliggity) bytes static)"
