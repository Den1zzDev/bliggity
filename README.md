# bliggity

An **unofficial fork and rewrite** of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood) (`0.0.20`), powered in-process by Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories):

- **[maria-rcks/bit](https://github.com/maria-rcks/bit)** (`vendor/bit/lib/`): in-process Git engine for repo discovery, object store, packed/loose refs, index, status diffs, rename detection, commit history, ahead/behind, and `xdiff` line diffing — **0 `git` subprocess forks** when loading or sitting idle.
- **[maria-rcks/bh](https://github.com/maria-rcks/bh)** (`vendor/bh/json.blood`): pure-Blood JSON parser used for GitHub pull request status output.

Both Blood and `bliggity` are experimental pre-1.0 software. Fallback `git` subprocesses run for mutating commands, network operations, the full-screen `ctrl+l` graph viewer (`git log --graph`), and `W`-marked branch comparisons (`git diff A...B`).

> `bliggity` is an independent unofficial fork. It is not affiliated with, endorsed by, or sponsored by Simone Arpe (`ziggity`), `maria-rcks`, or the Blood language maintainers.

[![License: GPL-2.0-only](https://img.shields.io/badge/License-GPL--2.0--only-blue.svg)](LICENSE)

## Why bliggity (and when to use upstream ziggity)

If you want the most feature-complete Git TUI today — interactive rebase execution, AI commit generation, mouse drag-to-copy, per-block conflict editing, custom keybinding remaps, background auto-fetch, and Windows/macOS/Android releases — use upstream [ziggity](https://github.com/simoarpe/ziggity).

Use `bliggity` when you want a smaller, lower-memory, zero-idle-subprocess Blood-native Git TUI on Linux `x86_64`, or when you want to see `maria-rcks/bit`, `maria-rcks/bh`, and Blood's `pkg/tui` working together in one static musl binary.

## Benchmark comparison against upstream `ziggity`

All numbers come from running upstream `ziggity`'s own `docs/bench/bench.py` (`--reps 3 --window 10`) on the `ziggity` repository (`e0d7f269`), comparing the final static musl `dist/bliggity` (`0.1.0`) against locally built `ziggity` (`0.77.0-dev`, `zig build -Doptimize=ReleaseSafe`). Sanitized per-run data and binary SHA-256 hashes live in [docs/bench/results.json](docs/bench/results.json).

Lower is better on every row.

| Metric | `bliggity 0.1.0` | `ziggity 0.77.0-dev` | What it means |
| --- | ---: | ---: | --- |
| Binary size | **1.9 MiB** (`1,982,704 B`) | 2.4 MiB (`2,464,360 B`) | **20% smaller** static executable |
| Dynamic libraries linked | **0** (static musl) | 0 (static) | Both ship zero runtime library deps |
| Process startup (median of 30) | **0.130 ms** | 0.189 ms | **1.45x faster** `--version` floor |
| Git subprocesses to load repo | **0** | 20 | Reads run in-process via `maria-rcks/bit` |
| Peak git processes in parallel | **0** | 6 | No startup fork burst |
| Network during load | **none** | none | Neither blocks startup on network |
| Resident memory once settled (median) | **3.14 MiB** | 13.18 MiB | **4.2x lower** idle RSS |
| Peak resident memory (median of per-run peaks) | **4.88 MiB** | 15.12 MiB | **3.1x lower** (per-run peaks: 3.98–8.44 vs 13.23–16.90 MiB) |
| Git subprocesses over 10 s idle | **0** | 38 | Zero idle polling forks |
| Own CPU time over 10 s | **0 ms** | 0 ms | Both round below `ps`'s 10 ms granularity |
| Total CPU including git children | **0 ms** | 195.1 ms | No child `git` CPU burned while idle |

### Key takeaways

- **Zero subprocess reads on load/idle**: `maria-rcks/bit` reads refs, status, commits, remotes, stashes, and diffs straight from `.git/` in-process.
- **Fast startup**: `main()` handles `--help` and `--version` before initializing the TUI or opening the repository, and `build.sh` drops `@llvm.global_ctors` (mirroring `maria-rcks/bit/build.sh`).
- **Low flat memory**: Binary extension filtering, `stat`-based `512 KiB` caps on disk previews, and immediate `lib.Store` closing keep settled RSS at `3.14 MiB` on the benchmarked `ziggity` repo checkout.
- **Honest workload note**: Upstream `ziggity` runs a background `git fetch --all` (~3 s after startup) and polls refs every 2 s during the 10 s window, which explains part of its idle subprocess and child CPU totals. See [docs/comparison.md](docs/comparison.md).

## Quick start

Install these tools first:

- Blood `0.0.20` (auto-selected via `toolchain: "0.0.20"` in `package.blood`)
- Clang `16` or later and `lld`
- `musl` (`/usr/lib/x86_64-linux-musl`) or `zig` (used for its bundled `x86_64-linux-musl` libc)
- `git` on `PATH` (for mutations, network ops, `ctrl+l` graph, `W` diff, and tests)

Build, verify, and run inside any Git repository:

```sh
git clone https://github.com/Den1zzDev/bliggity.git
cd bliggity
./scripts/verify.sh
./dist/bliggity
```

Press `?` inside the app for the scrollable, filterable keybindings overlay, `@` for the command log (starts at `0 git subprocesses spawned!`), and `q` to quit.

## Essential keybindings

| Key | Action |
| --- | --- |
| `1`–`5` | Focus Status (spinning ASCII donut) / Files / Branches / Commits / Stash |
| `j` / `k` / arrows | Move selection or scroll |
| `h` / `l` | Cycle side panels |
| `tab` | Toggle focus between side panel and Diff |
| `z` / `\|` | Maximize Diff / Side-by-side diff view (with word highlights) |
| `space` | Stage file · checkout branch · apply stash |
| `a` · `c` · `A` · `d` | Stage all · commit dialog (50/72 counts) · amend · discard |
| `enter` | Line/hunk staging view (`space` stage, `d` discard, `\` switch side, `J`/`K` hunk) |
| `/` · `` ` `` | Live file filter · toggle flat / tree view |
| `i` · `g` · `t` · `ctrl+l` | Rebase plan preview · reset menu · revert · commit graph viewer |
| `f` · `p` · `P` | Fetch · pull · smart push (offers `--force-with-lease` on rejection) |
| `s` · `W` · `m` · `ctrl+z` · `ctrl+r` | Sort / stash menu · mark branch diff · conflict resolver · undo · recent repos |
| `y` · `@` · `?` · `R` · `q` | OSC 52 yank · command log · help · refresh via `bit` · quit |

Full table (including modal keys and mouse wheel): [docs/keybindings.md](docs/keybindings.md).

## What works today and what is missing

`bliggity 0.1.0` covers everyday Git inspection, staging, committing, branching, stashing, and diffing, and has clear gaps compared to upstream `ziggity`:

- **Rebase plan (`i`) is preview-only**: You can cycle `pick`/`reword`/`edit`/`squash`/`fixup`/`drop` in the modal, but executing `git rebase -i` is not wired yet.
- **No AI commit or PR drafting yet**: `config.blood` parses `ai.command` and `ai.commit.*`, but generation is not wired in `0.1.0`.
- **No custom keybinding remapping or `command.<key>` execution yet**.
- **No background auto-fetch or live reflog undo picker**: `ctrl+z` runs `git reset --soft HEAD@{1}`; fetch runs on `f`.
- **No mouse click-to-focus or drag-to-copy**: Mouse wheel scrolling works across lists, staging, graph, and modals (including Reset/Stash/Conflict menus); `y` copies the active item via OSC 52.
- **No directory collapse key in tree view yet**: `` ` `` switches between flat and indented tree display; collapsing directories interactively is not wired yet.
- **ASCII-only text input in modals/filters**: Modals accept printable ASCII (`32..126`) and do not handle bracketed paste (`Event.Paste`) yet.
- **UTF-8 filenames assumed**: Index paths are decoded lossily via `from_utf8_lossy` when passed to `git` commands.
- **PR status badges are not auto-fetched**: `parse_pr_list_json` and `find_pr_for_branch` are unit-tested with `bh.parse_json`; `load_pr_statuses` is implemented but not called on startup yet.
- **Linux `x86_64` tested only**.

See [docs/features.md](docs/features.md) for the complete panel-by-panel breakdown.

## Go deeper

- [Architecture](docs/ARCHITECTURE.md): Layer split, `maria-rcks/bit` and `maria-rcks/bh` integration, `pkg/tui` custom host loop, and static musl build pipeline.
- [Comparison with upstream `ziggity`](docs/comparison.md): Honest point-by-point comparison of speed, memory, architecture, and missing features.
- [Features](docs/features.md): Panel-by-panel status (implemented vs partial vs missing).
- [Keybindings](docs/keybindings.md): Every active keybinding across panels, modals, and mouse wheel.
- [Configuration](docs/configuration.md): Annotated INI reference for every setting parsed today.
- [Benchmarks](docs/bench/README.md): How to reproduce the numbers using upstream `ziggity`'s harness.
- [Changelog](CHANGELOG.md): Release history in Keep a Changelog format.
- [Contributing](CONTRIBUTING.md): Setup, `./scripts/verify.sh`, rules, and PR workflow.
- [Security](SECURITY.md): Reporting vulnerabilities, config trust boundaries, and known gaps.
- [Origins](ORIGINS.md) & [Third-party licenses](THIRD_PARTY_LICENSES.md): Exact upstream commits and license texts.
- [Agent guide](AGENTS.md): Repository map and enforced invariants.
- [Code of conduct](CODE_OF_CONDUCT.md): Contributor Covenant v2.1.

## Transparency and license

Most of the initial code and documentation came from AI coding agents working under maintainer direction. Contributions written by hand, assisted by AI, or generated by coding agents are all accepted — disclose which tool or model you used in each pull request per [CONTRIBUTING.md](CONTRIBUTING.md).

`bliggity` is licensed under **GPL-2.0-only** because it vendors library code from `maria-rcks/bit` (GPL-2.0-only). Upstream `ziggity` (`MIT`), `bh` (`MIT`), and `bit`'s transitive licenses (`LGPL-2.1-or-later`, `MIT`, Unicode) are included under `vendor/`. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
