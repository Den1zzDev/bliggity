# Comparison between bliggity and upstream ziggity

This page compares the unofficial Blood fork `bliggity 0.1.0` against upstream [simoarpe/ziggity](https://github.com/simoarpe/ziggity) (`0.77.0-dev` built locally from `e0d7f269afa0fd2df6a10750a8b71ba21502bded`).

## Benchmarks

Both binaries ran on the `ziggity` repository (`e0d7f269`) using upstream `ziggity`'s `docs/bench/bench.py --reps 3 --window 10`. The sanitized raw output and binary SHA-256 hashes live in [docs/bench/results.json](bench/results.json).

| Metric | `bliggity 0.1.0` | `ziggity 0.77.0-dev` |
| --- | ---: | ---: |
| Binary size | 1.9 MiB (`1,982,704 B`) | 2.4 MiB (`2,464,360 B`) |
| Dynamic libraries linked | 0 (static musl) | 0 (static) |
| Process startup (median of 30) | 0.130 ms | 0.189 ms |
| Git subprocesses to load repository | 0 | 20 |
| Peak git processes in parallel | 0 | 6 |
| Network during load | none | none |
| Resident memory once settled (median) | 3.14 MiB | 13.18 MiB |
| Peak resident memory (median of per-run peaks) | 4.88 MiB | 15.12 MiB |
| Git subprocesses over 10 seconds idle | 0 | 38 |
| Own CPU time over 10 seconds | 0 ms | 0 ms |
| Total CPU including git children | 0 ms | 195.1 ms |

Per-run RSS peaks across the 3 repetitions were `3.98`, `8.44`, and `4.88 MiB` for `bliggity`, and `13.23`, `15.12`, and `16.90 MiB` for `ziggity`.

During the 10-second idle window, upstream `ziggity` runs a background `git fetch --all` about 3 seconds after startup and polls refs every 2 seconds. `bliggity 0.1.0` does not auto-fetch or poll in the background, so its idle subprocess and child CPU counts stay at zero. On the initial load burst alone, before any fetch, `bliggity` spawns 0 `git` processes and `ziggity` spawns 20.

## Where bliggity is ahead

- `maria-rcks/bit` reads status, branches, tags, remotes, commits, stashes, and diffs in-process without spawning `git`.
- The static binary is `1,982,704 B`, smaller than `2,464,360 B` on the same Linux `x86_64` machine.
- Median `--version` startup is `0.130 ms`, faster than `0.189 ms`.
- Settled RSS is `3.14 MiB` and median peak RSS is `4.88 MiB`, lower than `13.18 MiB` and `15.12 MiB`.
- The terminal UI uses Blood's `pkg/tui` and `pkg/terminal` with no C UI library.

## Where upstream ziggity is ahead

- Upstream `ziggity` executes interactive rebases, generates AI commit and pull request messages, resolves conflicts block by block, supports mouse click and drag-to-copy, remaps keys, runs custom shell commands, provides an HTTPS credential askpass helper, and auto-fetches in the background.
- Upstream `ziggity` runs on macOS, Linux, Windows, and Android (Termux). `bliggity 0.1.0` is tested on Linux `x86_64` only.
- Zig `0.17.1` is more mature than pre-alpha Blood `0.0.20`.
- Upstream `ziggity` uses MIT. `bliggity` uses GPL-2.0-only because it vendors `maria-rcks/bit`.
