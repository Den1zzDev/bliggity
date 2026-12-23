# Comparison: `bliggity` vs upstream `ziggity`

An honest point-by-point comparison between this unofficial Blood fork (`bliggity 0.1.0`) and upstream [simoarpe/ziggity](https://github.com/simoarpe/ziggity) (`0.77.0-dev` built locally from `e0d7f269afa0fd2df6a10750a8b71ba21502bded`).

## Benchmarks

Both tools were measured on the `ziggity` repository (`e0d7f269`) using upstream `ziggity`'s own `docs/bench/bench.py --reps 3 --window 10`. Sanitized raw output with binary SHA-256 hashes is saved in [docs/bench/results.json](bench/results.json).

| Metric | `bliggity 0.1.0` | `ziggity 0.77.0-dev` |
| --- | ---: | ---: |
| Binary size | **1.9 MiB** (`1,979,952 B`) | 2.4 MiB (`2,464,360 B`) |
| Dynamic libraries linked | **0** (static musl) | 0 (static) |
| Process startup (median of 30) | **0.119 ms** | 0.198 ms |
| Git subprocesses to load repo | **0** | 20 |
| Peak git processes in parallel | **0** | 7 |
| Network during load | **none** | none |
| Resident memory once settled (median) | **3.14 MiB** | 13.00 MiB |
| Peak resident memory (median of per-run peaks) | **5.74 MiB** | 13.00 MiB |
| Git subprocesses over 10 s idle | **0** | 37 |
| Own CPU time over 10 s | **0 ms** | 0 ms |
| Total CPU including git children | **0 ms** | 214.2 ms |

Per-run RSS peaks across the 3 repetitions: `bliggity` (`4.59`, `5.74`, `5.89 MiB`) vs `ziggity` (`11.86`, `14.42`, `13.00 MiB`).

Note the workload difference: during the 10-second idle window, upstream `ziggity` runs a background `git fetch --all` (~3 s after startup) and polls refs every 2 s. `bliggity` does not auto-fetch or poll in the background in `0.1.0`, so its idle subprocess and child CPU counts stay at zero. Even on the initial load burst alone (before any fetch), `bliggity` spawns `0` git processes versus `ziggity`'s `20`.

## Where `bliggity` wins

- **In-process reads via `maria-rcks/bit`**: Loading status, branches, tags, remotes, commits, stashes, and diffs never spawns `git`.
- **Smaller static binary**: `1,979,952 B` vs `2,464,360 B` on the same Linux `x86_64` host.
- **Faster startup**: `0.119 ms` vs `0.198 ms` median `--version`.
- **Lower memory**: `3.14 MiB` settled / `5.74 MiB` median peak vs `13.00 MiB` / `13.00 MiB`.
- **Zero-dependency Blood TUI stack**: Built on `pkg/tui` and `pkg/terminal` with no C UI library.

## Where upstream `ziggity` is ahead

- **Feature completeness**: Interactive rebase execution, AI commit/PR generation, per-block conflict editing, mouse click & drag-to-copy, custom keybinding remaps, custom shell commands, HTTPS credential askpass helper, and background auto-fetch.
- **Platform support**: Tested on macOS, Linux, Windows, and Android (Termux). `bliggity 0.1.0` is tested on Linux `x86_64` only.
- **Ecosystem maturity**: Zig `0.17.1` is far more mature than pre-alpha Blood `0.0.20`.
- **License flexibility**: Upstream `ziggity` is MIT. `bliggity` is GPL-2.0-only because it vendors `maria-rcks/bit`.
