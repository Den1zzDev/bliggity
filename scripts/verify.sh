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
  vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/jgit-edl.txt vendor/bit/licenses/lgpl-2.1.txt \
  vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
  vendor/bh/LICENSE vendor/bh/json.blood \
  vendor/ziggity/LICENSE \
  docs/ARCHITECTURE.md docs/comparison.md docs/features.md docs/keybindings.md docs/configuration.md docs/AUTH.md \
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
set +e
lint_out=$(blood lint src/ 2>&1)
lint_rc=$?
set -e
echo "$lint_out"
if [ "$lint_rc" -gt 1 ]; then
  echo "blood lint exited unexpectedly with status $lint_rc" >&2
  exit 1
fi
if echo "$lint_out" | grep -qE ': error(\[|:)'; then
  echo "blood lint reported errors" >&2
  exit 1
fi

echo "[4/7] Running blood test..."
blood test

echo "[5/7] Building binary..."
./build.sh

echo "[6/7] Checking binary linkage..."
if [ "$(uname -s)" = "Darwin" ]; then
  otool -L dist/bliggity
  link_kind="dynamic macOS"
else
  ldd_out=$(ldd dist/bliggity 2>&1 || true)
  echo "ldd: $ldd_out"
  if echo "$ldd_out" | grep -q '=>'; then
    echo "expected static binary with no dynamic libraries" >&2
    exit 1
  fi
  link_kind="static"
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
set +e
./dist/bliggity -C "$empty_dir" >/dev/null 2>&1
rc_cflag=$?
./dist/bliggity "$empty_dir" >/dev/null 2>&1
rc_pos=$?
set -e
if [ "$rc_cflag" -ne 1 ]; then
  echo "expected exit 1 for -C outside git repo, got $rc_cflag" >&2
  exit 1
fi
if [ "$rc_pos" -ne 1 ]; then
  echo "expected exit 1 for positional path outside git repo, got $rc_pos" >&2
  exit 1
fi
helper_dir=$(mktemp -d)
trap 'rm -rf "$helper_dir" "$empty_dir"' EXIT
printf 'pick 1111111111111111111111111111111111111111 one\n' > "$helper_dir/todo"
./dist/bliggity --sequence-editor "$helper_dir/todo" "$helper_dir/target"
if ! grep -q '^pick 1111' "$helper_dir/target"; then
  echo "hidden --sequence-editor helper did not copy the todo" >&2
  exit 1
fi
mkdir -p "$helper_dir/git/rebase-merge"
printf 'reword abcdef1234567890 two\n' > "$helper_dir/git/rebase-merge/done"
printf 'REWORDED\n' > "$helper_dir/git/.bliggity_reword_42_abcdef1234567890.tmp"
./dist/bliggity --rebase-editor "$helper_dir/git" "42" "$helper_dir/msg"
if ! grep -q '^REWORDED' "$helper_dir/msg"; then
  echo "hidden --rebase-editor helper did not apply reword message" >&2
  exit 1
fi
printf 'reword ../outside two\n' > "$helper_dir/git/rebase-merge/done"
printf 'BAD\n' > "$helper_dir/outside.tmp"
rm -f "$helper_dir/msg_bad"
./dist/bliggity --rebase-editor "$helper_dir/git" "42" "$helper_dir/msg_bad"
if [ -e "$helper_dir/msg_bad" ]; then
  echo "hidden --rebase-editor helper accepted non-hex hash" >&2
  exit 1
fi

bin_size=$(stat -c%s dist/bliggity 2>/dev/null || stat -f%z dist/bliggity)
echo "PASS: all verification checks succeeded (${bin_size} bytes ${link_kind})"
