# bliggity

An **unofficial fork and rewrite** of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood) (`0.0.20`), powered in-process by Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories):

- **[maria-rcks/bit](https://github.com/maria-rcks/bit)** (`vendor/bit/lib/`): in-process Git engine for repo discovery, object store, packed/loose refs, index, status diffs, rename detection, commit history, ahead/behind, and `xdiff` line diffing — **0 `git` subprocess forks** when loading or sitting idle.
- **[maria-rcks/bh](https://github.com/maria-rcks/bh)** (`vendor/bh/json.blood`): pure-Blood JSON parser used for GitHub pull request status badges.

Both Blood and `bliggity` are experimental pre-1.0 software. Fallback `git` subprocesses run only for mutating and network operations (`add`, `commit`, `checkout`, `merge`, `rebase`, `stash`, `fetch`, `pull`, `push`, `git apply` for hunk/line staging, and `undo`).

> `bliggity` is an independent unofficial fork. It is not affiliated with, endorsed by, or sponsored by Simone Arpe (`ziggity`), `maria-rcks`, or the Blood language maintainers.

[![License: GPL-2.0-only](https://img.shields.io/badge/License-GPL--2.0--only-blue.svg)](LICENSE)

## Why bliggity (and when to use upstream ziggity)

If you want the most feature-complete Git TUI today — AI commit generation, mouse drag-to-copy, per-block conflict editing, custom keybinding remaps, background auto-fetch, and Windows/macOS/Android releases — use upstream [ziggity](https://github.com/simoarpe/ziggity).

Use `bliggity` when you want the smallest, lowest-memory, zero-idle-subprocess Blood-native Git TUI on Linux `x86_64`, or when you want to see `maria-rcks/bit`, `maria-rcks/bh`, and Blood's `pkg/tui` working together in one static musl binary.

## Benchmark comparison against upstream `ziggity`

All numbers come from running upstream `ziggity`'s own `docs/bench/bench.py` (`--reps 3 --window 10`) on the `ziggity` repository, comparing static musl `dist/bliggity` (`0.1.0`) against locally built `ziggity` (`0.77.0`, `zig build -Doptimize=ReleaseSafe`). Raw per-run data lives in [docs/bench/results.json](docs/bench/results.json).

Lower is better on every row.

| Metric | `bliggity 0.1.0` | `ziggity 0.77.0` | What it means |
| --- | ---: | ---: | --- |
| Binary size | **1.9 MB** (`1,944,304 B`) | 2.4 MB (`2,464,360 B`) | **21% smaller** static executable |
| Dynamic libraries linked | **0** (static musl) | 0 (static) | Both ship zero runtime library deps |
| Process startup (median of 30) | **0.154 ms** | 0.273 ms | **1.77x faster** `--version` floor |
| Git subprocesses to load repo | **0** | 20 | Reads run in-process via `maria-rcks/bit` |
| Peak git processes in parallel | **0** | 7 | No startup fork burst |
| Network during load | **none** | none | Neither blocks startup on network |
| Resident memory once settled | **3.11 MiB** | 9.42 MiB | **3.0x lower** idle RSS |
| Peak resident memory while loading | **5.13 MiB** | 11.31 MiB | **2.2x lower** peak RSS |
| Git subprocesses over 10 s idle | **0** | 38 | Zero idle polling forks |
| Own CPU time over 10 s | **0 ms** | 0 ms | Both round below `ps`'s 10 ms granularity |
| Total CPU including git children | **0 ms** | 187.4 ms | No child `git` CPU burned while idle |

### Key takeaways

- **Zero subprocess reads**: `maria-rcks/bit` reads refs, status, commits, remotes, stashes, and diffs straight from `.git/` in-process.
- **Instant startup**: `main()` handles `--help` and `--version` before initializing the TUI or opening the repository, and `build.sh` drops `@llvm.global_ctors` (mirroring `maria-rcks/bit/build.sh`).
- **Low flat memory**: Skipping binary extensions and capping inline text diff previews at `512 KiB` keeps RSS at `3.11 MiB` settled even on repos full of media assets.
- **Honest scope caveat**: Upstream `ziggity` does more work during those 10 s (a background fetch after ~3 s and periodic ref polling), which accounts for part of its higher subprocess and CPU count. See [docs/comparison.md](docs/comparison.md) for the full breakdown.

## Quick start

Install these tools first:

- Blood `0.0.20` (auto-selected via `toolchain: "0.0.20"` in `package.blood`)
- Clang `16` or later and `lld`
- `musl` (`/usr/lib/x86_64-linux-musl`) or `zig` (used for its bundled `x86_64-linux-musl` libc)
- `git` on `PATH` (for mutations, network ops, and tests)

Build, verify, and run inside any Git repository:

```sh
git clone https://github.com/Den1zzDev/bliggity.git
cd bliggity
./scripts/verify.sh
./dist/bliggity
```

Press `?` inside the app for the searchable keybindings overlay, `@` for the command log (starts at `0 git subprocesses spawned!`), and `q` to quit.

## Essential keybindings

| Key | Action |
| --- | --- |
| `1`–`5` | Focus Status (spinning ASCII donut) / Files / Branches / Commits / Stash |
| `j` / `k` / arrows | Move selection |
| `h` / `l` | Cycle side panels |
| `tab` | Toggle focus between side panel and Diff |
| `z` / `\|` | Maximize Diff / Side-by-side diff view |
| `space` | Stage file · checkout branch · apply stash |
| `a` · `c` · `A` · `d` | Stage all · commit dialog (50/72 guide) · amend · discard |
| `enter` | Line/hunk staging view (`space` stage, `d` discard, `\` switch side, `J`/`K` hunk) |
| `/` · `` ` `` | Live file filter · toggle file tree view |
| `i` · `g` · `t` · `ctrl+l` | Rebase plan preview · reset menu · revert · commit graph viewer |
| `f` · `p` · `P` | Fetch · pull · smart push (offers `--force-with-lease` on rejection) |
| `s` · `m` · `ctrl+z` · `ctrl+r` | Sort / stash menu · conflict resolver · undo · recent repos |
| `y` · `@` · `?` · `R` · `q` | OSC 52 yank · command log · help · refresh via `bit` · quit |

Full table: [docs/keybindings.md](docs/keybindings.md).

## What works today and what is missing

`bliggity 0.1.0` covers everyday Git inspection, staging, committing, branching, stashing, and diffing, and has clear gaps compared to upstream `ziggity`:

- **Rebase plan (`i`) is preview-only**: You can pick/reword/edit/squash/fixup/drop in the modal, but executing the plan via `git rebase -i` is not wired yet.
- **No AI commit or PR drafting yet**: `config.blood` parses `ai.command` and `ai.commit.*`, but generation is not wired in `0.1.0`.
- **No custom keybinding remapping or `command.<key>` execution yet**.
- **No background auto-fetch or live reflog undo picker**: `ctrl+z` runs `git reset --soft HEAD@{1}`; fetch runs on `f`.
- **No mouse drag-to-copy or click-to-focus**: Mouse wheel scrolling is supported; `y` copies the active item via OSC 52.
- **Linux `x86_64` tested only**: Other platforms and Windows consoles have not been tested yet.
- **PR status badges are parsed, not auto-fetched on startup**: `load_pr_statuses` (`bh`/`gh`) is tested with `bh.parse_json`; background startup polling is not wired yet.

See [docs/features.md](docs/features.md) for the complete panel-by-panel breakdown.

## Go deeper

- [Architecture](docs/ARCHITECTURE.md): Layer split, `maria-rcks/bit` and `maria-rcks/bh` integration, `pkg/tui` custom host loop, and static musl LTO pipeline.
- [Comparison with upstream `ziggity`](docs/comparison.md): Honest point-by-point comparison of speed, memory, architecture, and missing features.
- [Features](docs/features.md): Panel-by-panel status (implemented vs not yet ported).
- [Keybindings](docs/keybindings.md): Every active keybinding by context.
- [Configuration](docs/configuration.md): Annotated INI reference for every setting parsed today.
- [Benchmarks](docs/bench/README.md): How to reproduce the numbers using upstream `ziggity`'s harness.
- [Changelog](CHANGELOG.md): Release history in Keep a Changelog format.
- [Contributing](CONTRIBUTING.md): Setup, `./scripts/verify.sh`, rules, and PR workflow.
- [Security](SECURITY.md): Reporting vulnerabilities, config trust boundaries, and known gaps.
- [Origins](ORIGINS.md) & [Third-party licenses](THIRD_PARTY_LICENSES.md): Exact upstream commits and license terms.
- [Agent guide](AGENTS.md): Repository map and enforced invariants.
- [Code of conduct](CODE_OF_CONDUCT.md): Contributor Covenant v2.1.

## Transparency and license

Most of the initial code and documentation came from AI coding agents working under maintainer direction. Contributions written by hand, assisted by AI, or generated by coding agents are all accepted — disclose which tool or model you used in each pull request per [CONTRIBUTING.md](CONTRIBUTING.md).

`bliggity` is licensed under **GPL-2.0-only** because it vendors library code from `maria-rcks/bit` (GPL-2.0-only). See [LICENSE](LICENSE), [NOTICE](NOTICE), and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
