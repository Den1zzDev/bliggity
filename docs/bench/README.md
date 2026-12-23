# Benchmarks

`bliggity` is benchmarked directly using upstream `ziggity`'s own `docs/bench/bench.py` harness (which compiles `gitshim.c` to count every `git` subprocess, peak parallelism, and child CPU via `wait4`, samples RSS every 5 ms for the first 3 s and 100 ms after, and times 30 `--version` launches).

## Reproducing

```sh
# 1. Build static bliggity
./build.sh

# 2. Clone and build upstream ziggity (needs Zig 0.17.1)
git clone --depth 1 https://github.com/simoarpe/ziggity /tmp/ziggity
(cd /tmp/ziggity && zig build -Doptimize=ReleaseSafe)

# 3. Run ziggity's own bench.py comparing dist/bliggity vs ziggity
python3 /tmp/ziggity/docs/bench/bench.py \
  --ziggity ./dist/bliggity \
  --lazygit /tmp/ziggity/zig-out/bin/ziggity \
  --repo /tmp/ziggity \
  --reps 3 --window 10 \
  --json docs/bench/results.json
```

Note that `bench.py`'s `--ziggity` slot is `bliggity` and `--lazygit` slot is upstream `ziggity` in that command.

## Snapshot

[results.json](results.json) records the 2026-12-23 Linux `x86_64` run comparing `bliggity 0.1.0` (`1,944,304 B`, static musl) against `ziggity 0.77.0` (`2,464,360 B`, static `ReleaseSafe`):

- Binary size: `1.9 MB` vs `2.4 MB`
- Dynamic libraries: `0` vs `0`
- Startup median (30 runs): `0.154 ms` vs `0.273 ms`
- Git subprocesses to load repo: `0` vs `20`
- Peak parallel git processes: `0` vs `7`
- Settled / peak RSS: `3.11 MiB` / `5.13 MiB` vs `9.42 MiB` / `11.31 MiB`
- Git subprocesses over 10 s idle: `0` vs `38`
- Own CPU / total CPU over 10 s: `0 ms` / `0 ms` vs `0 ms` / `187.4 ms`
