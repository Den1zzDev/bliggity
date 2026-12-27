# Comparison between bliggity and upstream ziggity

This page compares `bliggity 0.3.1` (Blood `0.0.25`) against upstream [simoarpe/ziggity](https://github.com/simoarpe/ziggity) (`0.77.0-dev` baseline at `e0d7f269afa0fd2df6a10750a8b71ba21502bded`). The table below records the `0.3.1` snapshot in [docs/bench/results.json](bench/results.json) alongside `0.3.0`, `0.2.0`, and `0.1.0` so improvements and regressions stay visible.

## Benchmarks

Both binaries ran on the `ziggity` repository using upstream `ziggity`'s `docs/bench/bench.py --reps 3 --window 10`. Sanitized raw output and binary SHA-256 hashes live in [docs/bench/results.json](bench/results.json).

| Metric | `bliggity 0.3.1` (`0.0.25`) | `bliggity 0.3.0` (`0.0.22`) | `bliggity 0.2.0` (`0.0.22`) | `ziggity 0.77.0-dev` |
| --- | ---: | ---: | ---: | ---: |
| Binary size | `1.95 MiB` (`2,046,672 B`) | `1.95 MiB` (`2,039,680 B`) | `2.33 MiB` (`2,442,008 B`) | `2.35 MiB` (`2,464,360 B`) |
| Dynamic libraries linked | 0 (static musl) | 0 (static musl) | 0 (static musl) | 0 (static) |
| Process startup (median of 30) | `0.117 ms` | `0.098 ms` | `0.109 ms` | `0.192 ms` |
| Git subprocesses to load repository | 0 | 0 | 0 | 20 |
| Peak git processes in parallel | 0 | 0 | 0 | 7 |
| Network during load | none | none | none | none |
| Resident memory once settled (median) | `3.36 MiB` | `3.71 MiB` | `3.86 MiB` | `13.11 MiB` |
| Peak resident memory (median of per-run peaks) | `3.37 MiB` | `6.05 MiB` | `7.39 MiB` | `13.11 MiB` |
| Git subprocesses over 10 seconds idle | 0 | 0 | 0 | 39 |
| Own CPU time over 10 seconds | `0 ms` | `0 ms` | `0 ms` | `0 ms` |
| Total CPU including git children | `0 ms` | `0 ms` | `0 ms` | `55.3 ms` |

Upgrading to Blood `0.0.25` in `bliggity 0.3.1` adds `+6,992 B` (`+0.3%`) to the static binary versus `0.3.0` while cutting settled RSS from `3.71 MiB` to **`3.36 MiB`** and median per-run peak RSS from `6.05 MiB` to **`3.37 MiB`** (`-44.3%` vs `0.3.0`, and below `0.1.0`'s `4.88 MiB`). Compared with `ziggity 0.77.0-dev`, `bliggity 0.3.1` is `417,688 B` (`16.9%`) smaller with roughly one-quarter the settled RSS (`3.36 MiB` vs `13.11 MiB`).

## Where bliggity is ahead

- `maria-rcks/bit` reads status, branches, tags, remotes, commits, stashes, reflogs, and diffs in-process without spawning `git`.
- The static musl binary is `17.2%` smaller than upstream `ziggity` (`2,039,680 B` vs `2,464,360 B`) with sub-`0.1 ms` `--version` startup.
- Interactive rebase plans execute through pure-Blood helpers without requiring an external editor, and conflict resolution works per block inside the TUI (preserving CRLF/mixed line endings).
- Login delegates to host CLIs (`gh`, `cafe`) or `git credential approve` without storing tokens in repo config or logs (and without `sh -c`); PR loading never touches startup or idle loops.
- The terminal UI uses Blood's `pkg/tui` and `pkg/terminal` with no C UI library and only 1 direct dependency (`tui`, 6 locked packages) after trimming unused deps in `0.3.0`.

## Where upstream ziggity is still ahead or different

- Upstream `ziggity` runs on macOS, Linux, Windows, and Android (Termux). `bliggity 0.3.1` is tested on Linux `x86_64` only. macOS arm64 builds are supported in theory from source (`build.sh`, `_NSGetExecutablePath`, `open`, BSD-safe scripts; Command Line Tools expected rather than full `Xcode.app`), but the maintainer does not own a Mac and has no way to test macOS builds.
- Upstream `ziggity` enables background auto-fetch polling by default; `bliggity` keeps zero idle work by default and makes fetch opt-in.
- Upstream `ziggity` includes mouse drag selection inside dialogs, custom patch and rebase-magic workflows, commit metadata editing, worktrees and submodules panels, bisect navigation, GPG signature verification, range selection across lists, global `/` filtering on branches/commits/tags, AI PR description generation, in-TUI HTTPS askpass prompts, and automatic SSH/HTTPS fallback.
- Upstream `ziggity` offers more granular progress and cancellation on mutations; `bliggity` queues operations on one worker thread and waits for an active child on quit.
- Zig `0.17.1` is more mature than pre-alpha Blood `0.0.25`.
- Upstream `ziggity` uses MIT. `bliggity` uses GPL-2.0-only because it vendors `maria-rcks/bit`.

## Compared with lazygit and gitui

- **lazygit**: `bliggity` covers daily file, staging, branch, commit, stash, and diff workflows, interactive rebase plans, undo, remote and tag actions, mouse focus and copy, key remaps, custom commands, and PR badges while keeping reads in-process. `lazygit` still leads on range selection, worktrees, bisect, custom patch magic, commit copy/paste, global filtering, pull/push mode menus, and staging line-range selection.
- **gitui**: `bliggity` shares keyboard-driven staging and low overhead, and adds an inline DAG, side-by-side word diffs, OSC 52 yank, mouse focus and copy, and auth/PR support. `gitui` still leads on submodule support, GPG signing workflows, and cross-platform benchmarks on giant repositories.
