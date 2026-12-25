#!/usr/bin/env bash
# Install bliggity (binary, man page, and licenses) into PREFIX (default: ~/.local).
# Usage:
#   ./scripts/install.sh                    # installs dist/bliggity (builds it if missing)
#   PREFIX=/usr/local sudo ./scripts/install.sh
#   ./scripts/install.sh --from-bin /path/to/bliggity
#   ./scripts/install.sh --from-release [v0.2.0]
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
PREFIX="${PREFIX:-$HOME/.local}"
BIN_SRC=""
FROM_RELEASE=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --from-bin)
      BIN_SRC="${2:?missing path for --from-bin}"
      shift 2
      ;;
    --from-release)
      if [ "${2:-}" != "" ] && [[ "${2:-}" != --* ]]; then
        FROM_RELEASE="$2"
        shift 2
      else
        FROM_RELEASE="latest"
        shift
      fi
      ;;
    --prefix)
      PREFIX="${2:?missing path for --prefix}"
      shift 2
      ;;
    -h|--help)
      sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "install.sh: unknown option '$1'" >&2
      exit 2
      ;;
  esac
done

WORK_DIR=""
cleanup() {
  if [ -n "$WORK_DIR" ]; then
    rm -rf "$WORK_DIR"
  fi
}
trap cleanup EXIT

install_file() {
  local mode="$1" src="$2" dst="$3"
  mkdir -p "$(dirname "$dst")"
  install -m "$mode" "$src" "$dst"
}

sha256_check() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c "$1"
  else
    shasum -a 256 -c "$1"
  fi
}

if [ -n "$FROM_RELEASE" ]; then
  platform="$(uname -sm)"
  if [ "$platform" != "Linux x86_64" ]; then
    echo "install.sh: prebuilt release binaries are currently Linux x86_64 only (detected: $platform)." >&2
    echo "Run ./scripts/install.sh without --from-release to build from source (macOS builds are untested)." >&2
    exit 1
  fi
  WORK_DIR=$(mktemp -d)
  if [ "$FROM_RELEASE" = "latest" ]; then
    api_url="https://api.github.com/repos/Den1zzDev/bliggity/releases/latest"
    tag=$(curl -fsSL "$api_url" | python3 -c "import json,sys; print(json.load(sys.stdin)['tag_name'])")
  else
    tag="$FROM_RELEASE"
  fi
  if ! [[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$ ]]; then
    echo "install.sh: invalid release tag '$tag'" >&2
    exit 1
  fi
  ver="${tag#v}"
  tarball="bliggity-${ver}-linux-x86_64.tar.gz"
  base="https://github.com/Den1zzDev/bliggity/releases/download/${tag}"
  curl -fsSL "${base}/${tarball}" -o "${WORK_DIR}/${tarball}"
  curl -fsSL "${base}/SHA256SUMS.txt" -o "${WORK_DIR}/SHA256SUMS.txt"
  (cd "$WORK_DIR" && awk -v f="$tarball" '$2 == f { print; found=1 } END { exit !found }' SHA256SUMS.txt > one.sha256 && sha256_check one.sha256)
  tar -xzf "${WORK_DIR}/${tarball}" -C "$WORK_DIR"
  STAGE="${WORK_DIR}/bliggity-${ver}-linux-x86_64"
  install_file 755 "${STAGE}/bliggity" "${PREFIX}/bin/bliggity"
  install_file 644 "${STAGE}/bliggity.1" "${PREFIX}/share/man/man1/bliggity.1"
  for f in LICENSE NOTICE ORIGINS.md THIRD_PARTY_LICENSES.md \
    vendor/bit/LICENSE vendor/bit/THIRD-PARTY.md \
    vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/jgit-edl.txt vendor/bit/licenses/lgpl-2.1.txt \
    vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
    vendor/bh/LICENSE vendor/ziggity/LICENSE; do
    if [ -f "${STAGE}/${f}" ]; then
      install_file 644 "${STAGE}/${f}" "${PREFIX}/share/licenses/bliggity/${f}"
    fi
  done
  install_file 644 "${STAGE}/README.md" "${PREFIX}/share/doc/bliggity/README.md"
  install_file 644 "${STAGE}/CHANGELOG.md" "${PREFIX}/share/doc/bliggity/CHANGELOG.md"
else
  if [ -z "$BIN_SRC" ]; then
    BIN_SRC="${ROOT}/dist/bliggity"
    if [ ! -x "$BIN_SRC" ]; then
      "$ROOT/build.sh" "$BIN_SRC"
    fi
  fi
  if [ ! -x "$BIN_SRC" ]; then
    echo "install.sh: binary not executable: $BIN_SRC" >&2
    exit 1
  fi
  install_file 755 "$BIN_SRC" "${PREFIX}/bin/bliggity"
  install_file 644 "${ROOT}/packaging/man/bliggity.1" "${PREFIX}/share/man/man1/bliggity.1"
  for f in LICENSE NOTICE ORIGINS.md THIRD_PARTY_LICENSES.md \
    vendor/bit/LICENSE vendor/bit/THIRD-PARTY.md \
    vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/jgit-edl.txt vendor/bit/licenses/lgpl-2.1.txt \
    vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
    vendor/bh/LICENSE vendor/ziggity/LICENSE; do
    install_file 644 "${ROOT}/${f}" "${PREFIX}/share/licenses/bliggity/${f}"
  done
  install_file 644 "${ROOT}/README.md" "${PREFIX}/share/doc/bliggity/README.md"
  install_file 644 "${ROOT}/CHANGELOG.md" "${PREFIX}/share/doc/bliggity/CHANGELOG.md"
fi

echo "installed: ${PREFIX}/bin/bliggity"
"${PREFIX}/bin/bliggity" --version
case ":${PATH}:" in
  *":${PREFIX}/bin:"*) ;;
  *)
    echo "note: ${PREFIX}/bin is not on PATH. Add it with:"
    echo "  export PATH=\"${PREFIX}/bin:\$PATH\""
    ;;
esac
