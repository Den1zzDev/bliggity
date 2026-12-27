#!/usr/bin/env bash
# Builds a native binary for bliggity at dist/bliggity.
# On Linux: fully static, full-LTO, ICF-folded, outlined, stripped musl binary with:
#   - @llvm.global_ctors dropped (fast startup)
#   - .blood_blame string payloads blanked and @__blood_blame folded (keeps traps intact)
#   - direct ld.lld --gc-sections --icf=all --lto-O2 -mllvm -enable-machine-outliner=always
#     -mllvm -enable-merge-functions (requires /usr/lib/x86_64-linux-musl or `zig`).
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
cflags=$(sed -n 's/^cflags: //p' "$w/ir/MANIFEST.txt" | sed 's/-fPIC/-fno-pic/' | sed 's/-O3//')

# Drop runtime crash-reporter ctor for instant startup (mirrors maria-rcks/bit/build.sh),
# blank .blood_blame diagnostic name strings, and fold @__blood_blame to ret void
# while preserving all runtime trap/abort checks.
python3 - "$w/ir" <<'PYEOF'
import glob, os, re, sys
ir_dir = sys.argv[1]
ctor_pat = re.compile(r'^@llvm\.global_ctors = .*\n', re.M)
fn_pat = re.compile(r'(@\.fn_[0-9a-f]+ = hidden unnamed_addr constant )\[\d+ x i8\] c"[^"]*"(, section "\.blood_blame")')
blame_def = re.compile(r'(define hidden void @__blood_blame\([^)]*\)[^{]*\{)\n.*?\n\}', re.S)
call_blame = re.compile(r'^\s*call void @__blood_blame\(.*\)\n', re.M)
for p in glob.glob(os.path.join(ir_dir, "*.ll")):
    s = open(p).read()
    s2 = ctor_pat.sub("", s)
    s2 = fn_pat.sub(r'\1[1 x i8] c"\\00"\2', s2)
    s2 = blame_def.sub(r'\1\nentry:\n  ret void\n}', s2)
    s2 = call_blame.sub("", s2)
    if s2 != s:
        open(p, "w").write(s2)
PYEOF

mkdir "$w/o"
ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -c '"$cflags"' -Os -ffunction-sections -fdata-sections -flto=full -mllvm -mergefunc-use-aliases "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"

m="${MUSL:-/usr/lib/x86_64-linux-musl}"
if [ -d "$m" ] && [ -f "$m/libc.a" ]; then
  libgcc=$(clang --print-libgcc-file-name)
  ld.lld --error-limit=0 --lto-O2 -O2 --build-id=none --gc-sections --icf=all \
    -s -z now -z norelro -z noseparate-code -z noexecstack -m elf_x86_64 -static -no-pie \
    -mllvm -enable-machine-outliner=always -mllvm -enable-merge-functions \
    "$m/crt1.o" "$m/crti.o" "$w"/o/*.o "$m/libc.a" "$libgcc" "$m/crtn.o" -o "$out"
elif command -v zig >/dev/null 2>&1; then
  # Warm Zig's cached musl CRT/libc archives via a tiny dummy probe, then link directly with
  # ld.lld so full LTO, --icf=all, MergeFunctions, and MachineOutliner run across every shard.
  printf 'int main(void){return 0;}\n' > "$w/probe.c"
  zig_cmd=$(zig cc -target x86_64-linux-musl -static -v "$w/probe.c" -o "$w/probe" 2>&1 | grep '^ld.lld ' | tail -n 1 || true)
  crt1=$(printf '%s\n' "$zig_cmd" | tr ' ' '\n' | grep '/crt1\.o$' | head -n 1 || true)
  libc=$(printf '%s\n' "$zig_cmd" | tr ' ' '\n' | grep '/libc\.a$' | head -n 1 || true)
  libzigc=$(printf '%s\n' "$zig_cmd" | tr ' ' '\n' | grep '/libzigc\.a$' | head -n 1 || true)
  librt=$(printf '%s\n' "$zig_cmd" | tr ' ' '\n' | grep '/libcompiler_rt\.a$' | head -n 1 || true)
  if [ -n "$crt1" ] && [ -n "$libc" ] && [ -n "$librt" ]; then
    extra_libs=()
    if [ -n "$libzigc" ] && [ -f "$libzigc" ]; then extra_libs+=("$libzigc"); fi
    ld.lld --error-limit=0 --lto-O2 -O2 --entry=_start -z stack-size=16777216 \
      --build-id=none --gc-sections --icf=all -s -z now -z norelro -z noseparate-code -z noexecstack \
      -m elf_x86_64 -static -no-pie \
      -mllvm -enable-machine-outliner=always -mllvm -enable-merge-functions \
      "$crt1" "$w"/o/*.o "$libc" "${extra_libs[@]}" "$librt" -o "$out"
  else
    echo "build.sh: warning: could not parse Zig musl ld.lld args; falling back to clang -r + zig cc" >&2
    clang -Os -flto=full -fuse-ld=lld -r -nostdlib "$w"/o/*.o -o "$w/bliggity_lto.o"
    zig cc -target x86_64-linux-musl -static -Os -s \
      -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,noexecstack -Wl,-z,norelro \
      "$w/bliggity_lto.o" -o "$out"
  fi
else
  echo "build.sh: static musl build requires /usr/lib/x86_64-linux-musl or zig on PATH" >&2
  exit 1
fi

if command -v objcopy >/dev/null 2>&1; then
  objcopy --remove-section=.eh_frame --remove-section=.eh_frame_hdr --remove-section=.comment "$out" 2>/dev/null || true
fi

echo "built: $out ($(file_size "$out") bytes)"
