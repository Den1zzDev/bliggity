# Agent and contributor guide

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in Blood `0.0.20`. It uses [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh) in-process.

## Repository map

- `package.blood` and `package.lock` define the Blood manifest (`toolchain: "0.0.20"`, dependencies `tui`, `git`, and `regex`, and FFI symbols for `vendor/bit/lib/`).
- `vendor/bit/lib/` holds 40 Blood source files from `maria-rcks/bit` (GPL-2.0-only) for the in-process Git engine.
- `vendor/bh/json.blood` holds the pure-Blood JSON parser from `maria-rcks/bh` (MIT) for pull request status output.
- `src/main.blood` handles fast `--help` and `--version` exits and root service wiring.
- `src/model.blood` defines domain structs, enums, sorting, and the author palette and initials.
- `src/config.blood` parses INI config from `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, and `<git_dir>/{ziggity,bliggity}.ini`.
- `src/textmatch.blood` implements ASCII case-insensitive search, subsequence fuzzy match, timestamp and age formatting, base64 encoding for OSC 52, and the single-line sanitizer.
- `src/git_engine.blood` loads `RepoSnapshot` and diff previews in-process via `lib.diff_lines`, and runs subprocess `git` for mutating and network commands.
- `src/diff.blood` parses unified diffs, adapts in-process `xdiff`, and builds single-hunk and single-line raw-byte patches.
- `src/worddiff.blood` computes bounded LCS word-level diff spans.
- `src/sidebyside.blood` aligns side-by-side diff rows with old and new line numbers and word spans.
- `src/filetree.blood` builds the flattened directory tree for the Files panel.
- `src/graphlanes.blood` calculates inline DAG lanes with a hollow `○` HEAD marker.
- `src/donut.blood` computes the rotating ASCII torus for the Status panel about splash.
- `src/prstatus.blood` defines the pull request status loader and `bh.parse_json` decoder.
- `src/app.blood` holds `App` state, key and mouse handlers, modals, and refresh logic.
- `src/tui_view.blood` renders the declarative `pkg/tui` view.
- `src/tui_host.blood` runs the custom `pkg/tui` host loop with zero idle ticks unless the Status donut is visible, and emits OSC 52 sequences.
- `src/bliggity_tests.blood` contains unit, real-repository `TempDir`, pull request JSON, and headless `pkg/tui` tests.
- `build.sh` builds the static musl LTO stripped binary at `dist/bliggity`.
- `packaging/` holds `man/bliggity.1`, `arch/PKGBUILD`, `debian/{control,copyright,changelog}`, and `rpm/bliggity.spec`.
- `scripts/install.sh` installs the binary, man page, docs, and licenses under `PREFIX` (default `~/.local`).
- `scripts/build-packages.sh` and `scripts/build-packages.py` build `.tar.gz`, `.deb`, `.rpm`, `.pkg.tar.zst`, and `SHA256SUMS.txt` into `dist/packages/`.
- `scripts/verify.sh` runs the 7-step verification gate.
- `docs/` holds `ARCHITECTURE.md`, `comparison.md`, `features.md`, `keybindings.md`, `configuration.md`, `bench/README.md`, and `bench/results.json`.

## Enforced rules

1. Keep primary Git read paths in-process through `vendor/bit/lib/`. Only `ctrl+l` (`git log --graph`) and `W`-marked branch diffs (`git diff A...B`) call `git` for reads.
2. Keep `vendor/bit/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/*`, `vendor/bh/LICENSE`, `vendor/ziggity/LICENSE`, `LICENSE` (GPL-2.0-only), `NOTICE`, `ORIGINS.md`, and `THIRD_PARTY_LICENSES.md` accurate whenever vendored files change.
3. Never auto-read `.ziggity.ini` from a working tree.
4. Pass explicit `args: Vec<str>` arrays to `std.sys.Command` without a shell. Always place `--` before path operands in `git add`, `git restore`, and `git checkout`.
5. Keep build outputs (`.blood/`, `dist/`, `*.o`, `*.ll`) out of git.
6. Run `./scripts/verify.sh` before committing or opening a pull request.
