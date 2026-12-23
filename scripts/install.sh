#!/usr/bin/env bash
# Install bliggity (binary, man page, and licenses) into PREFIX (default: ~/.local).
# Usage:
#   ./scripts/install.sh                    # installs dist/bliggity (builds it if missing)
#   PREFIX=/usr/local sudo ./scripts/install.sh
#   ./scripts/install.sh --from-bin /path/to/bliggity
#   ./scripts/install.sh --from-release [v0.1.0]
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

TMPDIR=""
cleanup() {
  if [ -n "$TMPDIR" ]; then
    rm -rf "$TMPDIR"
  fi
}
trap cleanup EXIT

if [ -n "$FROM_RELEASE" ]; then
  TMPDIR=$(mktemp -d)
  if [ "$FROM_RELEASE" = "latest" ]; then
    api_url="https://api.github.com/repos/Den1zzDev/bliggity/releases/latest"
    tag=$(curl -fsSL "$api_url" | python3 -c "import json,sys; print(json.load(sys.stdin)['tag_name'])")
  else
    tag="$FROM_RELEASE"
  fi
  ver="${tag#v}"
  tarball="bliggity-${ver}-linux-x86_64.tar.gz"
  base="https://github.com/Den1zzDev/bliggity/releases/download/${tag}"
  curl -fsSL "${base}/${tarball}" -o "${TMPDIR}/${tarball}"
  curl -fsSL "${base}/SHA256SUMS.txt" -o "${TMPDIR}/SHA256SUMS.txt"
  (cd "$TMPDIR" && grep "  ${tarball}$" SHA256SUMS.txt > one.sha256 && sha256sum -c one.sha256)
  tar -xzf "${TMPDIR}/${tarball}" -C "$TMPDIR"
  STAGE="${TMPDIR}/bliggity-${ver}-linux-x86_64"
  install -Dm755 "${STAGE}/bliggity" "${PREFIX}/bin/bliggity"
  install -Dm644 "${STAGE}/bliggity.1" "${PREFIX}/share/man/man1/bliggity.1"
  for f in LICENSE NOTICE ORIGINS.md THIRD_PARTY_LICENSES.md \
    vendor/bit/LICENSE vendor/bit/THIRD-PARTY.md \
    vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/lgpl-2.1.txt \
    vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
    vendor/bh/LICENSE vendor/ziggity/LICENSE; do
    if [ -f "${STAGE}/${f}" ]; then
      install -Dm644 "${STAGE}/${f}" "${PREFIX}/share/licenses/bliggity/${f}"
    fi
  done
  install -Dm644 "${STAGE}/README.md" "${PREFIX}/share/doc/bliggity/README.md"
  install -Dm644 "${STAGE}/CHANGELOG.md" "${PREFIX}/share/doc/bliggity/CHANGELOG.md"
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
  install -Dm755 "$BIN_SRC" "${PREFIX}/bin/bliggity"
  install -Dm644 "${ROOT}/packaging/man/bliggity.1" "${PREFIX}/share/man/man1/bliggity.1"
  for f in LICENSE NOTICE ORIGINS.md THIRD_PARTY_LICENSES.md \
    vendor/bit/LICENSE vendor/bit/THIRD-PARTY.md \
    vendor/bit/licenses/blood-MIT.txt vendor/bit/licenses/lgpl-2.1.txt \
    vendor/bit/licenses/musl-MIT.txt vendor/bit/licenses/unicode.txt \
    vendor/bh/LICENSE vendor/ziggity/LICENSE; do
    install -Dm644 "${ROOT}/${f}" "${PREFIX}/share/licenses/bliggity/${f}"
  done
  install -Dm644 "${ROOT}/README.md" "${PREFIX}/share/doc/bliggity/README.md"
  install -Dm644 "${ROOT}/CHANGELOG.md" "${PREFIX}/share/doc/bliggity/CHANGELOG.md"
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
