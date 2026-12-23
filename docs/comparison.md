# Comparison: `bliggity` vs upstream `ziggity`

An honest point-by-point comparison between this unofficial Blood fork (`bliggity 0.1.0`) and upstream [simoarpe/ziggity](https://github.com/simoarpe/ziggity) (`0.77.0` built locally from `e0d7f269`).

## Benchmarks

Both tools were measured on the `ziggity` repository using upstream `ziggity`'s own `docs/bench/bench.py --reps 3 --window 10`. Raw output is saved in [docs/bench/results.json](bench/results.json).

| Metric | `bliggity 0.1.0` | `ziggity 0.77.0` |
| --- | ---: | ---: |
| Binary size | **1.9 MB** (`1,944,304 B`) | 2.4 MB (`2,464,360 B`) |
| Dynamic libraries linked | **0** (static musl) | 0 (static) |
| Process startup (median of 30) | **0.154 ms** | 0.273 ms |
| Git subprocesses to load repo | **0** | 20 |
| Peak git processes in parallel | **0** | 7 |
| Network during load | **none** | none |
| Resident memory once settled | **3.11 MiB** | 9.42 MiB |
| Peak resident memory while loading | **5.13 MiB** | 11.31 MiB |
| Git subprocesses over 10 s idle | **0** | 38 |
| Own CPU time over 10 s | **0 ms** | 0 ms |
| Total CPU including git children | **0 ms** | 187.4 ms |

Note the workload difference: during the 10-second idle window, upstream `ziggity` runs a background `git fetch --all` (~3 s after startup) and polls refs every 2 s. `bliggity` does not auto-fetch or poll in the background in `0.1.0`, so its idle subprocess and child CPU counts stay at zero. Even on the initial load burst alone (before any fetch), `bliggity` spawns `0` git processes versus `ziggity`'s `20`.

## Where `bliggity` wins

- **In-process reads via `maria-rcks/bit`**: Loading status, branches, tags, remotes, commits, stashes, and diffs never spawns `git`.
- **Smaller static binary**: `1.9 MB` vs `2.4 MB` on the same Linux `x86_64` host.
- **Faster startup**: `0.154 ms` vs `0.273 ms` median `--version`.
- **Lower memory**: `3.11 MiB` settled / `5.13 MiB` peak vs `9.42 MiB` / `11.31 MiB`.
- **Zero-dependency Blood TUI stack**: Built on `pkg/tui` and `pkg/terminal` with no C UI library.

## Where upstream `ziggity` is ahead

- **Feature completeness**: Interactive rebase execution, AI commit/PR generation, per-block conflict editor, mouse click & drag-to-copy, custom keybinding remaps, custom shell commands, HTTPS credential askpass helper, and background auto-fetch.
- **Platform support**: Tested on macOS, Linux, Windows, and Android (Termux). `bliggity 0.1.0` is tested on Linux `x86_64` only.
- **Ecosystem maturity**: Zig `0.17.1` is far more mature than pre-alpha Blood `0.0.20`.
- **License flexibility**: Upstream `ziggity` is MIT. `bliggity` is GPL-2.0-only because it vendors `maria-rcks/bit`.
