# Agent and contributor guide

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in Blood (`0.0.20`), powered in-process by [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh).

## Repository map

- `package.blood` / `package.lock`: Blood manifest (`toolchain: "0.0.20"`, deps `tui`, `git`, `regex`, FFI symbols for `vendor/bit/lib/`).
- `vendor/bit/lib/`: 40 Blood source files from `maria-rcks/bit` (GPL-2.0-only) providing the in-process Git engine.
- `vendor/bh/json.blood`: pure-Blood JSON parser from `maria-rcks/bh` (MIT) for PR status output.
- `src/main.blood`: fast `--help` / `--version` CLI path and root service wiring.
- `src/model.blood`: domain structs, enums, sorting, and author palette/initials.
- `src/config.blood`: INI config parser (`BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, `<git_dir>/{ziggity,bliggity}.ini`).
- `src/textmatch.blood`: ASCII case-insensitive search, subsequence fuzzy match, timestamp/age formatting, base64 (for OSC 52), single-line sanitizer.
- `src/git_engine.blood`: in-process `RepoSnapshot`, file/commit diff previews via `lib.diff_lines`, and subprocess `git` mutation/network wrapper.
- `src/diff.blood`: unified diff parser, in-process `xdiff` adapter, single-hunk and single-line patch builders.
- `src/worddiff.blood`: bounded LCS word-level diff highlighter.
- `src/sidebyside.blood`: aligned side-by-side diff rows with old/new line numbers and word spans.
- `src/filetree.blood`: collapsible directory tree builder for Files panel.
- `src/graphlanes.blood`: inline DAG lane calculator with hollow `○` HEAD marker.
- `src/donut.blood`: rotating ASCII torus math for the Status panel about splash.
- `src/prstatus.blood`: PR status loader and `bh.parse_json` decoder.
- `src/app.blood`: `App` state, key/mouse handlers, modals, and refresh logic.
- `src/tui_view.blood`: declarative `pkg/tui` view renderer.
- `src/tui_host.blood`: custom `pkg/tui` host loop (zero idle tick unless Status donut is visible; OSC 52 emission).
- `src/bliggity_tests.blood`: unit, real-repo `TempDir`, PR JSON, and headless `pkg/tui` tests.
- `build.sh`: static musl LTO + stripped binary build to `dist/bliggity`.
- `scripts/verify.sh`: full verification gate.
- `docs/`: `ARCHITECTURE.md`, `comparison.md`, `features.md`, `keybindings.md`, `configuration.md`, `bench/README.md`, `bench/results.json`.

## Enforced rules

1. Keep primary Git read paths in-process via `vendor/bit/lib/` (`0` git subprocesses on load and while idle; only `ctrl+l` `git log --graph` and `W`-marked `git diff A...B` currently call `git`).
2. Keep `vendor/bit/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/*`, `vendor/bh/LICENSE`, `vendor/ziggity/LICENSE`, `LICENSE` (GPL-2.0-only), `NOTICE`, `ORIGINS.md`, and `THIRD_PARTY_LICENSES.md` accurate whenever vendored files change.
3. Never auto-read `.ziggity.ini` from a working tree.
4. Pass explicit `args: Vec<str>` arrays to `std.sys.Command` (no shell). Always use `--` before path operands in `git add`, `git restore`, and `git checkout`.
5. Keep build outputs (`.blood/`, `dist/`, `*.o`, `*.ll`) out of git.
6. Run `./scripts/verify.sh` before committing or opening a pull request.
