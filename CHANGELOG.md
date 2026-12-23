# Changelog

All notable changes to `bliggity` are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and `bliggity` aims to
follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Linux `x86_64` packaging for Arch (`packaging/arch/PKGBUILD`), Debian/Ubuntu (`packaging/debian/`), and RPM (`packaging/rpm/bliggity.spec`), plus `packaging/man/bliggity.1`.
- Local install script (`scripts/install.sh`) and package builder (`scripts/build-packages.sh`, `scripts/build-packages.py`).
- GitHub Actions release workflow (`.github/workflows/release.yml`) that builds native `.deb`, `.rpm`, `.pkg.tar.zst`, and `.tar.gz` artifacts on Ubuntu, Fedora, and Arch containers.

## [0.1.0] - 2026-12-23

Initial unofficial fork and Blood rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity). It uses [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh) in-process.

### Added
- In-process Git reads through `maria-rcks/bit` (`vendor/bit/lib/`). Covers summary, working-tree and index status, rename detection, local and remote branches, tags, remotes, commit history, unpushed commit markers, stash reflog, file diffs, annotated-tag peeling, and commit diffs with 0 `git` subprocess forks on load or while idle.
- Pure-Blood pull request JSON decoding through `maria-rcks/bh` (`vendor/bh/json.blood`), querying `BLIGGITY_BH` or `gh`. The helper is unit-tested, and automatic startup polling is not wired yet.
- Five-panel `pkg/tui` interface matching `ziggity`: Status with a rotating ASCII torus, Files with filter tabs, live `/` search, and flat or tree display with viewport scrolling, Branches, Remotes, and Tags with `branch_sort` applied on load and `W` merge-base ref diffing, Commits with an inline DAG, hollow `○` HEAD marker, and dead-lane collapsing, and Stash.
- Hunk and line staging view (`enter`) using raw-byte patch builders. Handles untracked `/dev/null` headers, CRLF, non-UTF-8 bytes, and missing final newlines, and writes exclusive `0600` temp files inside `git_dir` so linked worktrees work.
- Side-by-side diff view (`|`) with word-level highlights (`word_add_bg` and `word_del_bg`), fullscreen diff (`z`), soft-wrap rendering (`ctrl+w`), commit and amend dialogs with summary and body column counts, reset menu with `--hard` confirmation, untracked permanent-delete warning, error-checked conflict menu, rebase plan preview (`i`), commit graph viewer (`ctrl+l` running `git log --graph`), recent repository switcher (`ctrl+r`) with validation and cwd restore, command log (`@`), scrollable and filterable help overlay (`?`), mode-aware mouse wheel scrolling, resize and resume redraw handling, and OSC 52 yank (`y`).
- INI config loader supporting unquoted inline `#` and `;` comments. Reads `BLIGGITY_CONFIG` or `ZIGGITY_CONFIG` and `<git_dir>/{ziggity,bliggity}.ini`. Refuses working-tree `.ziggity.ini` and warns at startup.
- Static musl LTO build script (`build.sh`). Produces a `1,982,704 B` (`1.9 MiB`) binary with 0 dynamic libraries, `0.130 ms` median `--version` startup, `3.14 MiB` settled RSS, and `4.88 MiB` median per-run peak RSS.
- Verification script (`scripts/verify.sh`), SHA-256-pinned Blood `0.0.20` GitHub Actions CI, 14 unit, integration, and headless TUI tests (`src/bliggity_tests.blood`), complete third-party license texts (`vendor/ziggity/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/`), and a sanitized benchmark snapshot (`docs/bench/results.json`).
