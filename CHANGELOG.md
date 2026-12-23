# Changelog

All notable changes to `bliggity` are recorded here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and `bliggity` aims to
follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-23

Initial unofficial fork and Blood rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity), powered in-process by [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh).

### Added
- In-process Git repository reads via `maria-rcks/bit` (`vendor/bit/lib/`): summary, working-tree and index status, rename detection, local/remote branches, tags, remotes, commit history, unpushed commit markers, stash reflog, file diffs, annotated-tag peeling, and commit diffs with **0 `git` subprocess forks** on load or while idle.
- Pure-Blood PR status JSON decoder via `maria-rcks/bh` (`vendor/bh/json.blood`), querying `BLIGGITY_BH` or `gh` (helper tested; automatic startup polling not wired yet).
- 5-panel `pkg/tui` interface mirroring `ziggity`: Status (with spinning ASCII torus), Files (with filter tabs, live `/` search, and flat/tree toggle with viewport scroll), Branches/Remotes/Tags (with `branch_sort` applied on load and `W` merge-base ref diffing), Commits (with inline DAG, hollow `○` HEAD marker, and proper dead-lane collapsing), and Stash.
- Hunk and line staging view (`enter`) using raw-byte patch builders (supporting untracked `/dev/null` headers, CRLF, non-UTF-8 lines, and missing final newlines) and exclusive `0600` temp files inside `git_dir` (works in linked worktrees).
- Side-by-side diff view (`|`) with rendered word-level diff highlights (`word_add_bg` / `word_del_bg`), fullscreen diff (`z`), soft-wrap rendering (`ctrl+w`), commit/amend dialog with summary and body column counts, reset menu with `--hard` confirmation, untracked permanent-delete warning, error-checked conflict menu, rebase plan preview (`i`), commit graph viewer (`ctrl+l` via `git log --graph`), safe recent repos switcher (`ctrl+r`), command log (`@`), scrollable/filterable help overlay (`?`), mode-aware mouse wheel scrolling, resize/resume redraw handling, and OSC 52 clipboard yank (`y`).
- INI config loader supporting inline `#`/`;` comments (outside quotes), reading `BLIGGITY_CONFIG` / `ZIGGITY_CONFIG` and `<git_dir>/{ziggity,bliggity}.ini`, refusing working-tree `.ziggity.ini` with a startup warning.
- Static musl LTO build pipeline (`build.sh`) producing a `1,979,952 B` (`1.9 MiB`) standalone binary with `0` dynamic libraries, `0.119 ms` median `--version` startup, and `3.14 MiB` settled RSS (`5.74 MiB` median per-run peak).
- Verification gate (`scripts/verify.sh`), SHA-256-pinned Blood `0.0.20` GitHub Actions CI, 14 unit/integration/headless-TUI tests (`src/bliggity_tests.blood`), complete third-party license texts (`vendor/ziggity/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/`), and sanitized reproducible benchmark snapshot (`docs/bench/results.json`).
