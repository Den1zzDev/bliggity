# Changelog

All notable changes to `bliggity` are recorded here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and `bliggity` aims to
follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-23

Initial unofficial fork and Blood rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity), powered in-process by [maria-rcks/bit](https://github.com/maria-rcks/bit) and [maria-rcks/bh](https://github.com/maria-rcks/bh).

### Added
- In-process Git repository reads via `maria-rcks/bit` (`vendor/bit/lib/`): summary, working-tree and index status, rename detection, local/remote branches, tags, remotes, commit history, unpushed commit markers, stash reflog, file diffs, and commit diffs with **0 `git` subprocess forks** on load or while idle.
- Pure-Blood PR status JSON parsing via `maria-rcks/bh` (`vendor/bh/json.blood`), querying `BLIGGITY_BH` or `gh`.
- 5-panel `pkg/tui` interface mirroring `ziggity`: Status (with spinning ASCII torus), Files (with filter tabs, live `/` search, and collapsible tree toggle), Branches/Remotes/Tags, Commits (with inline DAG and hollow `○` HEAD marker), and Stash.
- Hunk and line staging view (`enter`), side-by-side diff view (`|`) with word-level diff spans, fullscreen diff (`z`), soft-wrap toggle (`ctrl+w`), commit/amend dialog with 50/72 counters, reset/stash/conflict menus, rebase plan preview (`i`), commit graph viewer (`ctrl+l`), recent repos switcher (`ctrl+r`), command log (`@`), searchable keybindings overlay (`?`), and OSC 52 clipboard yank (`y`).
- Smart push (`P`) that detects non-fast-forward rejection and offers `--force-with-lease`.
- INI config loader reading `BLIGGITY_CONFIG` / `ZIGGITY_CONFIG` and `<git_dir>/{ziggity,bliggity}.ini`, refusing working-tree `.ziggity.ini` with a startup warning.
- Static musl LTO build pipeline (`build.sh`) producing a `1.9 MB` standalone binary with `0` dynamic libraries, `0.154 ms` median `--version` startup, and `3.11 MiB` settled RSS.
- Verification script (`scripts/verify.sh`), unit/integration/headless-TUI test suite (`src/bliggity_tests.blood`), and reproducible benchmark snapshot (`docs/bench/results.json`).
