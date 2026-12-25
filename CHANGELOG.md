# Changelog

All notable changes to `bliggity` are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and `bliggity` aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Upgraded Blood toolchain and locked dependencies from `0.0.20` to `0.0.22` (`2,442,008 B` static musl binary, `+50,984 B` vs `0.0.20`, still `22,352 B` under `ziggity 0.77.0-dev`).

### Fixed

- Fixed Arch packaging job in `.github/workflows/release.yml` where `su -s /bin/bash builder -c '...' -- "$PWD" "${PKG_VERSION}"` swallowed `--` and passed `0.2.0` as `$1` (`cd: 0.2.0: No such file or directory`).

## [0.2.0] - 2026-12-25

### Added

- Non-blocking Git and CLI operations: a background worker thread runs fetch, pull, push, merge, rebase, cherry-pick, revert, reset, commit, interactive rebase, operation continuation, custom commands, AI drafts, PR queries, and auth checks. `std.sync.Channel` carries jobs and results, and `WakeChannel` wakes the UI without idle polling.
- Interactive rebase execution from the plan editor (`i`): actions `pick`, `reword` (with multiline message editor), `edit`, `squash`, `fixup`, and `drop`, reordering with `ctrl+j`/`ctrl+k`, and hidden `--sequence-editor` and `--rebase-editor` helpers. The operation menu (`m`) continues, skips, or aborts merge, rebase, cherry-pick, and revert, resets bisect, and refuses continue while conflicts remain.
- Per-block conflict resolver (`enter` on a conflicted file): `o` ours, `t` theirs, `b` both ours-first, `B` both theirs-first, `u` undo, `j`/`k` block navigation, and auto-stage once the last block resolves. Whole-file conflict actions sit on `space`.
- Reflog undo picker (`ctrl+z`) with confirmation (`--soft` reset) and redo (`ctrl+y`).
- Full commit message prefill on amend (`A`), `prepare-commit-msg` hook execution when enabled, and `--no-verify` commits (`w`).
- Remote and tag actions: add, edit, remove, and fetch remotes (`a`, `e`, `x`, `f`/`space`); create, checkout, delete, and push tags (`n`, `space`, `d`, `P`); tag at commit (`T`); detached checkout (`space`); and open PR or forge compare pages (`o`/`G`).
- Lazy PR badges: one-shot background load when Branches opens via `gh pr list` (GitHub, filtering fork PRs) or `cafe api` (git.cafe), parsed in pure Blood through `bh`.
- GitHub and git.cafe login (`L`): `gh auth login --web` plus `gh auth setup-git`, `cafe auth login` plus `cafe auth http setup`, masked personal access token fallback piped via stdin to `gh auth login --with-token` or `git credential approve` (never argv, logs, or config), and login status output. Allowed hosts are `github.com`, `*.ghe.com`, `git.cafe`, and `*.git.cafe`.
- UTF-8 text input with cursor editing and bracketed paste across modal fields and filters (`left`/`right`, `home`/`end`, `delete`, `ctrl+u`, `ctrl+w`, `ctrl+a`, `ctrl+e`).
- Non-UTF-8 path mutations via `--pathspec-from-file --pathspec-file-nul` with `0600` temp files or raw unlink, retaining raw index and worktree bytes in `FileStatus.raw_path`.
- Mouse click-to-focus, row selection, tree directory collapse, split-staging cursor placement, and drag-to-copy over unified, side-by-side, and staging views via OSC 52.
- Config wiring: `staging_split` (`off`/`on`/`auto`) and `\` toggle, `editor_command`/`editor_preset`/`editor_in_terminal` with suspended terminal editors and detached GUI editors, `command.<key>` custom commands with output viewer, `key.<action>` remaps, `commit_graph_scope`, opt-in `auto_fetch_ms`/`fetch_interval_secs` (default `0`), `pr_status`, `prepare_commit_msg_hook`, and optional AI commit drafting (`ai.command`, `ai.commit.*`, instructions file) via `ctrl+g`.
- Theoretical macOS source-build portability: target-gated `_NSGetExecutablePath` (`DarwinExeSys`, with relative-path `cwd` handling and verified `aarch64-apple-darwin` LLVM IR lowering) for interactive rebase helper paths, `open` browser launching on macOS, `blood build` fallback in `build.sh`, BSD-safe `install_file` and `shasum -a 256` fallback in `scripts/install.sh`, and `otool -L` / `stat -f%z` handling in `scripts/verify.sh`. Untested on macOS because the maintainer does not own a Mac and has no way to test it.
- Documentation (`docs/AUTH.md`, updated feature, keybinding, configuration, architecture, comparison, and security guides) and Linux `x86_64` packaging for Arch, Debian/Ubuntu, and RPM.
- Expanded test suite to 25 unit, integration, security, and headless TUI tests.

### Fixed

- Enforced the forge host allowlist (`github.com`, `*.ghe.com`, `git.cafe`, `*.git.cafe`, non-empty wildcard prefix) directly inside `is_valid_host`, restricted `is_valid_pr_url` to `https://` with valid ports (`1..=65535`), and passed macOS `open` without `--`.
- Suspended terminal editors and CLI login commands now close `terminal.Host` (restoring cooked termios and disabling alt screen, mouse, and Kitty keyboard modes), run with `own_group: false` so interactive children do not stall on `SIGTTIN`, check child exit codes, update `h.size()` and `cfg.title` on reopen, and refresh repo state after terminal editors return. On quit, `terminal.Host` closes before joining the background worker so slow jobs do not freeze the terminal in raw mode.
- Reset stale per-repo state (`prs`, `pr_status_attempted`, `marked_ref`, `redo_stack`, `staging_mode`, `conflict_mode`, filters, collapsed dirs, and cursors) on `ctrl+r` repository switch.
- Fixed mouse click/drag hit-testing in fullscreen and side-by-side diff modes (`src/mouse.blood`) and corrected off-by-one trailing column clipping in side-by-side drag copy.
- Hardened `write_repo_file_nofollow` to verify `ino`/`dev` before calling `std.os.ftruncate`, unified temp file creation behind `write_private_temp` (`O_CLOEXEC`), validated reflog/undo/redo OIDs with `is_hex_oid`, guarded unborn-HEAD and untracked-unlink paths with `is_safe_repo_rel_bytes`, passed `--ignore-missing` to `git hook run prepare-commit-msg`, passed `--no-edit` to `git merge`, moved Remotes fetch and Tags push to the background worker, clamped `auto_fetch_ms`/`fetch_interval_secs` against overflow, collapsed CRLF pastes to a single newline, rejected directories in `command_exists`, sanitized `BG_AI` output, and fixed unclosed conflict marker parsing.
- Verified `.github/workflows/release.yml` rejects tags that do not match `src/main.blood` `VERSION`, updated `scripts/build-packages.py` to sync RPM spec `Version`/`Release` and Arch `pkgver`, renamed `TMPDIR` to `WORK_DIR` in `scripts/install.sh`, checked `blood lint` exit status > 1 in `scripts/verify.sh`, aligned `packaging/debian/copyright` license list, and fixed `.BR cafe (1)` in `packaging/man/bliggity.1`.
- Removed unused `execv`, `umask`, and `unsetenv` entries from `package.blood` `ffi.symbols`.
- Corrected docs that previously listed `github.*` or only `staging.git.cafe` instead of the actual `github.com`, `*.ghe.com`, `git.cafe`, and `*.git.cafe` allowlist.

## [0.1.0] - 2026-12-23

Initial unofficial fork and Blood rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity). Uses [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh) in-process.

### Added

- In-process Git reads through `maria-rcks/bit` (`vendor/bit/lib/`): summary, working-tree and index status, rename detection, local and remote branches, tags, remotes, commit history, unpushed commit markers, stash reflog, file diffs, annotated-tag peeling, and commit diffs with 0 `git` subprocess forks on load or while idle.
- Pure-Blood pull request JSON decoding through `maria-rcks/bh` (`vendor/bh/json.blood`), unit-tested before automatic loading was wired.
- Five-panel `pkg/tui` interface matching `ziggity`: Status with rotating ASCII torus, Files with filter tabs, live `/` search, and flat or tree display, Branches, Remotes, and Tags with `branch_sort` and `W` merge-base diffing, Commits with inline DAG and hollow `○` HEAD marker, and Stash.
- Hunk and line staging view (`enter`) with raw-byte patch builders handling untracked `/dev/null` headers, CRLF, non-UTF-8 bytes, missing final newlines, and linked worktrees via exclusive `0600` temp files inside `git_dir`.
- Side-by-side diff view (`|`) with word-level highlights, fullscreen diff (`z`), soft-wrap (`ctrl+w`), commit and amend dialogs, reset menu with `--hard` confirmation, untracked permanent-delete warning, conflict menu, rebase plan preview (`i`), commit graph viewer (`ctrl+l`), recent repository switcher (`ctrl+r`), command log (`@`), filterable help overlay (`?`), mouse wheel scrolling, resize and resume redraw handling, and OSC 52 yank (`y`).
- INI config loader supporting unquoted inline `#` and `;` comments from `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, and `<git_dir>/{ziggity,bliggity}.ini`, refusing working-tree `.ziggity.ini`.
- Static musl LTO build script (`build.sh`): `1,982,704 B` (`1.9 MiB`) binary, 0 dynamic libraries, `0.130 ms` median `--version` startup, `3.14 MiB` settled RSS, and `4.88 MiB` median per-run peak RSS.
- Verification script (`scripts/verify.sh`), SHA-256-pinned Blood `0.0.20` GitHub Actions CI, 14 tests (`src/bliggity_tests.blood`), third-party license texts, and sanitized benchmark snapshot (`docs/bench/results.json`).
