#!/usr/bin/env bash
# Builds a native binary for bliggity at dist/bliggity.
# On Linux: fully static, LTO-optimized, stripped musl binary with @llvm.global_ctors
# dropped for fast startup (requires /usr/lib/x86_64-linux-musl or `zig`).
# On macOS (untested; maintainer does not own a Mac): delegates to `blood build`.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
out="${1:-$here/dist/bliggity}"
mkdir -p "$(dirname "$out")"

file_size() {
  stat -c%s "$1" 2>/dev/null || stat -f%z "$1"
}

if [ "$(uname -s)" = "Darwin" ]; then
  (cd "$here" && blood build bliggity.main -o "$out")
  echo "built (macOS, untested): $out ($(file_size "$out") bytes)"
  exit 0
fi

w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

(cd "$here" && blood build bliggity.main --emit ir -o "$w/ir")
cflags=$(sed -n 's/^cflags: //p' "$w/ir/MANIFEST.txt" | sed 's/-fPIC/-fno-pic/')
# Drop runtime crash-reporter ctor for instant startup (mirrors maria-rcks/bit/build.sh).
sed -i '/^@llvm.global_ctors = /d' "$w"/ir/*.ll

mkdir "$w/o"
if [ -d "${MUSL:-/usr/lib/x86_64-linux-musl}" ] && [ -f "${MUSL:-/usr/lib/x86_64-linux-musl}/libc.a" ]; then
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -Os -ffunction-sections -fdata-sections -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  m="${MUSL:-/usr/lib/x86_64-linux-musl}"
  clang -Os -flto=full -fuse-ld=lld -static -nostdlib -Wl,--gc-sections -Wl,-O2 -Wl,-s -Wl,--build-id=none \
    -Wl,-z,noexecstack -Wl,-z,norelro -Wl,-z,noseparate-code \
    "$m/crt1.o" "$m/crti.o" "$w"/o/*.o "$m/libc.a" "$(clang --print-libgcc-file-name)" "$m/crtn.o" -o "$out"
elif command -v zig >/dev/null 2>&1; then
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -Os -ffunction-sections -fdata-sections -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  # Run full cross-module LLVM LTO with clang+lld into a single native ELF object,
  # then link it statically against zig's bundled musl libc (0 dynamic libs).
  clang -Os -flto=full -fuse-ld=lld -r -nostdlib "$w"/o/*.o -o "$w/bliggity_lto.o"
  zig cc -target x86_64-linux-musl -static -Os -s \
    -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,noexecstack -Wl,-z,norelro \
    "$w/bliggity_lto.o" -o "$out"
else
  echo "build.sh: static musl build requires /usr/lib/x86_64-linux-musl or zig on PATH" >&2
  exit 1
fi

echo "built: $out ($(file_size "$out") bytes)"
