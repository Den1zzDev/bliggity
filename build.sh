#!/usr/bin/env bash
# Builds a fully static, LTO-optimized, stripped native binary for bliggity at dist/bliggity.
# Uses Blood LLVM IR emission + clang -O2 -fno-pic -flto=full (drops @llvm.global_ctors for
# sub-millisecond startup, mirroring maria-rcks/bit/build.sh).
# Links statically against musl (system /usr/lib/x86_64-linux-musl or zig's bundled musl)
# for 0 dynamic libraries and minimal RSS.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
out="${1:-$here/dist/bliggity}"
mkdir -p "$(dirname "$out")"

w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

(cd "$here" && blood build bliggity.main --emit ir -o "$w/ir")
cflags=$(sed -n 's/^cflags: //p' "$w/ir/MANIFEST.txt" | sed 's/-fPIC/-fno-pic/')
# Drop runtime crash-reporter ctor for instant startup (mirrors maria-rcks/bit/build.sh).
sed -i '/^@llvm.global_ctors = /d' "$w"/ir/*.ll

mkdir "$w/o"
if [ -d "${MUSL:-/usr/lib/x86_64-linux-musl}" ] && [ -f "${MUSL:-/usr/lib/x86_64-linux-musl}/libc.a" ]; then
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -O2 -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  m="${MUSL:-/usr/lib/x86_64-linux-musl}"
  clang -O2 -flto=full -fuse-ld=lld -static -nostdlib -Wl,--gc-sections -Wl,-O2 -Wl,-s -Wl,--build-id=none \
    -Wl,-z,norelro -Wl,-z,noseparate-code \
    "$m/crt1.o" "$m/crti.o" "$w"/o/*.o "$m/libc.a" "$(clang --print-libgcc-file-name)" "$m/crtn.o" -o "$out"
elif command -v zig >/dev/null 2>&1; then
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -Os -ffunction-sections -fdata-sections -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  # Run full cross-module LLVM LTO with clang+lld into a single native ELF object,
  # then link it statically against zig's bundled musl libc (0 dynamic libs).
  clang -Os -flto=full -fuse-ld=lld -r -nostdlib "$w"/o/*.o -o "$w/bliggity_lto.o"
  zig cc -target x86_64-linux-musl -static -Os -s \
    -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,norelro \
    "$w/bliggity_lto.o" -o "$out"
else
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -O2 -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  clang -O2 -flto=full -fuse-ld=lld -Wl,--gc-sections -Wl,-O2 -Wl,-s -Wl,--build-id=none \
    "$w"/o/*.o -o "$out"
fi

echo "built: $out ($(stat -c%s "$out") bytes)"
