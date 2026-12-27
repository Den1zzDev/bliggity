# Changelog

All notable changes to `bliggity` are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and `bliggity` aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-12-27

### Changed

- Upgraded Blood toolchain and all 6 locked `pkg/tui` dependencies from `0.0.22` (`0d07ddcf8972`) to `0.0.25` (`427981f4d5a5`) in `package.blood`, `package.lock`, and `.github/actions/setup-blood/action.yml` (including caching `~/.cache/blood/v1/pkgs` for Blood `0.0.23+` default stores).
- Blood `0.0.25` keeps `0` `git` subprocesses on load and idle, cuts settled RSS from `3.71 MiB` to **`3.36 MiB`** and median per-run peak RSS from `6.05 MiB` to **`3.37 MiB`** (`-44.3%` vs `0.3.0`, beating `0.1.0`'s `4.88 MiB`), with static binary size at `2,046,672 B` (`1.95 MiB`, `+6,992 B` vs `0.3.0`, **`-417,688 B` / `-16.9%` smaller than `ziggity 0.77.0-dev`**).
- Picks up Blood `0.0.23`–`0.0.25` compiler fixes (triangular pair loop miscompile fix from `0.0.22`, cold trap-section globals moved out of `.rodata` into `.blood_blame`, `view_escapes` and ownership check fixes).

## [0.3.0] - 2026-12-27

A major correctness, security, responsiveness, UX, and binary-size release on Blood `0.0.22`. Static binary size dropped **`-402,328 B` (`-16.5%`)** versus `0.2.0` (`2,039,680 B` / `1.95 MiB` vs `2,442,008 B` / `2.33 MiB`, and **`-424,680 B` / `-17.2%` smaller than `ziggity 0.77.0-dev`**), median per-run peak RSS dropped **`-1.34 MiB` (`-18.1%`, `7.39 -> 6.05 MiB`)**, settled RSS dropped **`-0.15 MiB` (`3.86 -> 3.71 MiB`)**, `--version` startup improved to **`0.098 ms`** median, and PTY first-frame load latency improved from `3.93 ms` to **`2.58 ms`** (`-34.4%`).

### Performance & Binary Size

- Rebuilt `build.sh` around direct `ld.lld` full-LTO linking (system musl or Zig's cached musl CRT/`libc.a`) with `--lto-O2 -O2 --build-id=none --gc-sections --icf=all -s -z now -z norelro -z noseparate-code -z noexecstack -mllvm -enable-machine-outliner=always -mllvm -enable-merge-functions`, dropping `@llvm.global_ctors`, blanking `.blood_blame` diagnostic string payloads, folding `@__blood_blame` to `ret void` (preserving all runtime traps/aborts), and removing `.eh_frame`/`.eh_frame_hdr`/`.comment` via `objcopy`. Emits a clear stderr warning if falling back to `clang -r + zig cc`.
- Removed unused `git`, `regex`, `diff`, and `walk` dependencies from `package.blood` and `package.lock` (`10 -> 6` locked packages).
- Removed double `RepoSnapshot` loading in `App.open()` and `RecentRepos` switching (uses `lib.open_repo()` for `Config.load`).
- Hoisted `lib.open_history(repo)` once outside the local branch loop in `src/git_engine.blood`.
- Added `lib.read_blob_capped` in `vendor/bit/lib/objects.blood` (checks loose headers via prefix inflate and non-delta pack entry sizes before full decompression) and checked `looks_binary_path` before reading tracked, staged, and commit blobs.
- Moved `prepare-commit-msg`, `git add -A`, checkout, branch create/delete, remote/tag mutations, stash ops, `W` branch diffs, and `ctrl+l` (`git log --graph`) onto the background worker thread.
- Shared one combined staged diff snapshot across `ai.commit.auto_title` and `ai.commit.auto_description` drafts.
- Drained `pending_jobs` with `std.mem.replace` (no `remove(0)`), marked `dirty = true` on dispatch, preserved specific `busy_label` strings, kept the Status donut animating during background jobs, and capped `conflict_undo` at 8 entries / `8 MiB`.
- Removed dead code (`load_pr_statuses`/`BLIGGITY_BH`, `run_ai_command`, `slice_columns`, `LogOrder.flag`, `App.range_anchor`, `pop_char`, `char_str`, unreachable `.Status 'R'` arm, and unused `ai_pr_instructions`).

### Added

- CLI path support: `bliggity [PATH]` and `bliggity -C PATH` (including `-C <dir> --version`, `-C <dir> --help`, and `-C <dir> -<bad>`).
- Push no-upstream handling (`BG_PUSH_SET_UPSTREAM` and `.ConfirmSetUpstream` modal offering `-u`) and tighter `--force-with-lease` rejection matching.
- Dynamic Help overlay (`?`) built from active `key.<action>` remaps and `command.<key>` bindings (including `ctrl+g`, `W`, `o`/`G`, `[`/`]`, `` ` ``, and `\`).
- `CommandLogEntry.output` preview and `enter` output viewer inside the command log (`@`).
- Per-lane DAG glyph colors in Commits, `PrState`-colored PR badges, responsive `fit_modal_size` overlays, `window_start` scrolling for `RecentRepos` (items 13–20 now visible), and `untracked_truncated` (`+`) indicator.
- Nested `.gitignore`, `.git/info/exclude`, `core.excludesFile`, `!negation`, `\#`/`\!` escapes, and `**` glob matching in `scan_untracked`.
- Atomic XDG recent repository storage under `$XDG_STATE_HOME/bliggity/recent` (falling back to `~/.bliggity_recent`).
- OSC 52 size cap (`MAX_OSC52_BYTES = 74_994`) and `$TMUX`/`$STY` passthrough wrapping.
- Key spec support for `backtab`, `insert`, `f1`–`f12`, and uppercase `Y`/`N` in confirm modals.
- Reusable `.github/actions/setup-blood` CI action with Blood `0.0.22` SHA-256 verification and caching, pinned `ubuntu-24.04` runners, and an `aarch64-apple-darwin` LLVM IR smoke check in `.github/workflows/ci.yml`.
- Expanded `src/bliggity_tests.blood` to 26 tests with a 17-part regression suite verified by 5 disposable-copy mutation probes (all 5 killed).

### Fixed

- Fixed `collect_unpushed` walking past merge bases on diverged branches by stopping at a bounded upstream-reachable set.
- Enforced `shift+`/`s-` against `MOD_SHIFT` and made `ctrl+`/`alt+` letter matching case-insensitive in `src/keymap.blood`.
- Fixed staging-mode drag-to-copy (including split panes), wide-glyph column slicing (`char_width`), and `soft_wrap` drag-copy alignment in `src/mouse.blood`.
- Fixed `command_exists` accepting broken symlinks and non-executable files (now uses `stat` and checks regular file + `0o111` execute bits).
- Fixed Help filter closing on `q`/`?` while typing a query, and bounded modal/graph keyboard scrolling.
- Fixed `ctrl+r` repository switching leaking `command_log`, `toast`, `diff_scroll`, `staging_cursor`, `busy_label`, `staging_split_override`, and stale in-flight `BgResult`s (`repo_gen` guard).
- Preserved CRLF and mixed EOL endings in `resolve_conflict_text` (switched from `.lines()` to `.split("\n")`) and reported clear errors for non-UTF-8 conflicted files.
- Fixed `build_line_patch_bytes` emitting `@@ -0,N` on single-line reverse patches of staged new files, and added quoted-path handling in `extract_new_file_path`.
- Honored `config.log_order` (`.Date`, `.AuthorDate`, and Kahn `.Topo`) in-process in `walk_commits`.
- Fixed `interactive rebase` assuming linear history (now verifies first-parent linearity and refuses merge commits).
- Prevented `BG_AI` and `BG_PREPARE_COMMIT_MSG` from overwriting user edits in the commit dialog via per-field `expected_gen`.
- Preserved both stdout and stderr via `combine_output` on failures, and capped `app.command_log` at 200 entries on the background path.
- Fixed UTF-8 column/character counts in commit and token modals (`display_width`/`scalar_len`), full-path/flag editor detection in `match_env_editor`, recent commit subjects + `[diff truncated]` markers in AI prompts, `/tree/<branch>` git.cafe compare fallback, nested subgroup validation for `git.cafe` only, and raised PR query limit from `50` to `100` (`--state open` for `gh`).
- Fixed Arch packaging job in `.github/workflows/release.yml` (`su -w PKG_VERSION`) so `.pkg.tar.zst` builds cleanly without swallowing `--`, and updated `publish-release` to extract release notes from `CHANGELOG.md`.
- Tightened `scripts/verify.sh` lint error matching (`: error(\[|:)`) and added `-C` and positional path CLI smoke checks.

### Security

- Routed untracked raw-path deletion through `unlink_repo_file_nofollow` (`DirFd.open_dir_at_nofollow_bytes`, `open_at_bytes`, `unlink_at_bytes`) instead of direct `unlink_bytes`.
- Removed `sh -c` from GitHub token login in `auth_login_job`: now runs `gh auth login --with-token` and `gh auth setup-git` as two explicit argv commands.
- Added 8-attempt `EEXIST` retry loop in `write_private_temp` (`O_CREAT | O_EXCL | O_CLOEXEC`, `0600`).
- Switched `load_reflog`, `load_stashes_in_process`, `read_config_text`, `load_ai_instructions`, and `--rebase-editor` `done` reads to bounded `read_regular_file_nofollow` with `from_utf8_lossy` where appropriate; validated relative `ai.commit.instructions` paths with `is_safe_repo_rel_path`.
- Keyed conflict detection and `file_map` on raw `Vec<u8>` paths to prevent lossy UTF-8 collisions.
- Added startup warnings for unknown config keys, invalid color indices, and working-tree `.bliggity.ini` files; deduplicated/overrode `command.<key>` across layers.

### Changed

- `package.blood` now declares only `tui` (6 locked packages); `src/main.blood` accepts `[PATH]` and `-C PATH`.
- Blood `0.0.22` (upgraded post-tag during `0.2.0`) is now part of the `v0.3.0` tag from the start.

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
