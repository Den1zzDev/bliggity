# Agent and contributor guide

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in Blood `0.0.25`. It embeds [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh) in-process.

## Repository map

- `package.blood` and `package.lock`: Blood manifest (`toolchain: "0.0.25"`, direct dependency `tui` with 6 locked packages, and FFI symbols for `vendor/bit/lib/` plus macOS `_NSGetExecutablePath`).
- `vendor/bit/lib/`: 26 `namespace lib` Blood source files from `maria-rcks/bit` (GPL-2.0-only) for the in-process Git engine.
- `vendor/bh/json.blood`: pure-Blood JSON parser from `maria-rcks/bh` (MIT) for pull request status output.
- `src/main.blood`: `[PATH]` and `-C PATH` CLI parsing, fast `--help` and `--version` exits, hidden `--sequence-editor` and `--rebase-editor` helpers (bounded `read_regular_file_nofollow`), and root service wiring (including `DarwinExeSys`).
- `src/model.blood`: domain structs, enums, sorting, author palette, and initials.
- `src/config.blood`: INI config loader for `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, and `<git_dir>/{ziggity,bliggity}.ini`.
- `src/textmatch.blood`: ASCII case-insensitive search, subsequence fuzzy match, timestamp and age formatting, base64 encoding for OSC 52, shell quoting, and single-line sanitization.
- `src/input.blood`: UTF-8 cursor editing, paste sanitization, and commit message split/join helpers.
- `src/keymap.blood`: key-spec parsing and `key.<action>` / `command.<key>` bindings.
- `src/layout.blood` and `src/mouse.blood`: shared layout metrics for click focus, row selection, and drag-to-copy via OSC 52.
- `src/conflict.blood`: conflict marker parser and per-block resolver.
- `src/editor.blood` and `src/ai.blood`: editor presets/templates and stdin/stdout AI commit draft filter.
- `src/background.blood`: `BgJob`/`BgResult`, worker thread loop, blocking test runner, and result application.
- `src/auth.blood`: GitHub and git.cafe remote detection, `gh`/`cafe` login delegation, stdin token fallback, cross-platform browser launch, and lazy PR badge requests.
- `src/git_engine.blood`: in-process `RepoSnapshot` and diff previews via `lib.diff_lines`, reflog loading, `prepare-commit-msg` execution, and subprocess `git` calls (including raw-path pathspec-file mutations).
- `src/diff.blood`: unified diff parsing, in-process `xdiff` adapter, and single-hunk/single-line raw-byte patch builders.
- `src/worddiff.blood` and `src/sidebyside.blood`: bounded LCS word-level spans and aligned side-by-side rows.
- `src/filetree.blood`, `src/graphlanes.blood`, and `src/donut.blood`: flattened Files tree, inline DAG lanes with hollow `○` HEAD marker, and Status ASCII torus.
- `src/prstatus.blood`: GitHub and git.cafe PR JSON parsers via `bh.parse_json`.
- `src/app.blood`: `App` state, `DarwinExeSys` (`_NSGetExecutablePath`) and Linux `/proc/self/exe` lookup, key and mouse dispatch, modals, and refresh logic.
- `src/tui_view.blood`: declarative `pkg/tui` view.
- `src/tui_host.blood`: custom `pkg/tui` host loop with zero idle ticks unless the Status donut is visible, background worker channels and `WakeChannel`, bracketed paste, clean `Host.close`/reopen suspension for interactive external commands, and OSC 52 output.
- `src/bliggity_tests.blood`: 26 unit, real-repository `TempDir`, conflict/rebase/auth/undo/raw-path/security/regression integration, PR JSON, and headless `pkg/tui` tests.
- `build.sh`: builds the static musl LTO stripped binary on Linux and delegates to `blood build` on macOS (untested; maintainer does not own a Mac).
- `packaging/`: `man/bliggity.1`, `arch/PKGBUILD`, `debian/{control,copyright,changelog}`, and `rpm/bliggity.spec`.
- `scripts/`: `install.sh` (POSIX/BSD-compatible install and SHA-256 verification), `build-packages.sh`, `build-packages.py` (`.tar.gz`, `.deb`, `.rpm`, `.pkg.tar.zst`, `SHA256SUMS.txt`), and `verify.sh` (7-step gate).
- `docs/`: `ARCHITECTURE.md`, `AUTH.md`, `comparison.md`, `features.md`, `keybindings.md`, `configuration.md`, `bench/README.md`, and `bench/results.json`.

## Enforced rules

1. Keep primary Git read paths in-process through `vendor/bit/lib/`. Only `ctrl+l` (`git log --graph`) and `W`-marked branch diffs (`git diff A...B --`) invoke `git` for reads.
2. Keep `vendor/bit/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/*`, `vendor/bh/LICENSE`, `vendor/ziggity/LICENSE`, `LICENSE` (GPL-2.0-only), `NOTICE`, `ORIGINS.md`, and `THIRD_PARTY_LICENSES.md` accurate whenever vendored files change.
3. Load config strictly from `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, and `<git_dir>/{ziggity,bliggity}.ini`. Refuse working-tree `.ziggity.ini` and `.bliggity.ini`.
4. Pass explicit `args: Vec<str>` arrays to `std.sys.Command` for internal Git and CLI commands. Guard refs, remotes, tags, and URLs with `is_safe_ref_arg` (reject leading `-`, `\r`, `\n`, `\0`) and insert `--` before operands where supported. Route non-UTF-8 paths through a `0600` `--pathspec-from-file --pathspec-file-nul` temp file. Treat `command.<key>`, `editor_command`, and `ai.command` as trusted-config shell commands only.
5. Validate untrusted forge values before use: `is_valid_host` (`github.com`, `*.ghe.com`, `git.cafe`, `*.git.cafe` with non-empty wildcard prefix), `is_valid_slug` for API paths, `has_no_line_breaks` for `git credential approve` stdin and tokens, and `is_valid_pr_url` (`https://`, allowlisted forge host, port `1..=65535`, no userinfo or controls). Launch `xdg-open -- <url>` on Linux, `open <url>` on macOS, or `termux-open-url <url>` on Termux.
6. Guard repository file reads, writes, and deletes with `is_safe_repo_rel_path` / `is_safe_repo_rel_bytes` and `O_NOFOLLOW` + `S_ISREG` (`read_repo_file_nofollow`, `write_repo_file_nofollow` using `ftruncate` after `ino`/`dev` verification, `unlink_repo_file_nofollow` using raw `DirFd` `*at_bytes`, `read_disk_preview_safe`, `read_regular_file_nofollow`). Write runtime temp files inside `git_dir` with `write_private_temp` (`O_CREAT | O_EXCL | O_CLOEXEC`, mode `0600`, nonce in name, retrying on `EEXIST`). Validate reflog/undo/redo OIDs with `is_hex_oid` and helper CLI arguments (`is_digits_only`, `is_hex_oid`) in `src/main.blood`.
7. Render dynamic and user-entered text through `v.text_untrusted(single_line(...))`. Strip C0, DEL, C1, surrogates, and BiDi controls in `is_text_scalar` and `sanitize_paste`.
8. Keep macOS code paths target-gated (`@target(os: "macos")` and `std.os.target() is .MacOs`) and shell scripts BSD-safe (`mkdir -p` + `install -m`, `shasum -a 256` fallback, `otool -L` and `stat -f%z` on Darwin). Document macOS as theoretically supported from source and untested because the maintainer does not own a Mac.
9. In GitHub Actions, pass inputs and job outputs through `env:`, validate version/tag strings before shell or package-spec use, scope `contents: write` to `publish-release` only, and match `SHA256SUMS.txt` filenames with exact string comparison (`awk -v f=... '$2 == f'`).
10. Keep build outputs, temp files, packages, local configs, and credentials out of git (see `.gitignore`), and run `./scripts/verify.sh` before committing or opening a pull request.
