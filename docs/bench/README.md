# Benchmarks

`bliggity` is benchmarked with upstream `ziggity`'s `docs/bench/bench.py` script. That script compiles `gitshim.c` to count each `git` subprocess, peak parallelism, and child CPU via `wait4`, samples RSS every 5 ms for the first 3 seconds and every 100 ms after, and times 30 `--version` runs.

## Reproducing

```sh
# 1. Build static bliggity
./build.sh

# 2. Clone upstream ziggity at the benchmarked commit and build (needs Zig 0.17.1)
git clone https://github.com/simoarpe/ziggity /tmp/ziggity
git -C /tmp/ziggity checkout e0d7f269afa0fd2df6a10750a8b71ba21502bded
(cd /tmp/ziggity && zig build -Doptimize=ReleaseSafe)

# 3. Run ziggity's bench.py comparing dist/bliggity against ziggity
python3 /tmp/ziggity/docs/bench/bench.py \
  --ziggity ./dist/bliggity \
  --lazygit /tmp/ziggity/zig-out/bin/ziggity \
  --repo /tmp/ziggity \
  --reps 3 --window 10 \
  --json docs/bench/results.json
```

In that command, `bench.py`'s `--ziggity` flag points to `bliggity`, and `--lazygit` points to upstream `ziggity`. Replace local paths with relative labels before committing `results.json`.

## Snapshot

[results.json](results.json) records the 2026-12-27 Linux `x86_64` run comparing `bliggity 0.3.1` (Blood `0.0.25`, `2,046,672 B`, static musl) against `ziggity 0.77.0-dev` (`2,464,360 B`, static `ReleaseSafe`, byte-identical to earlier baselines). No macOS benchmarks exist because the maintainer does not own a Mac.

- Binary size: `1.95 MiB` (`2,046,672 B`) for `bliggity 0.3.1` (`+6,992 B` vs `0.3.0` at `2,039,680 B`, `-395,336 B` / `-16.2%` vs `0.2.0` at `2,442,008 B`, `-417,688 B` / `-16.9%` vs `ziggity` at `2,464,360 B`).
- Dynamic libraries: `0` for both.
- Median startup across 30 runs: `0.117 ms` (min `0.100 ms`, p90 `0.162 ms`) for `bliggity 0.3.1` and `0.192 ms` (min `0.170 ms`, p90 `0.286 ms`) for `ziggity`.
- Git subprocesses to load repository: `0` for `bliggity 0.3.1` and `20` for `ziggity`.
- Peak parallel git processes: `0` for `bliggity 0.3.1` and `7` for `ziggity`.
- Settled median RSS: `3.36 MiB` (range `3.36` to `3.37 MiB`) for `bliggity 0.3.1` (`-0.35 MiB` vs `0.3.0` at `3.71 MiB`) and `13.11 MiB` (range `11.26` to `15.27 MiB`) for `ziggity`.
- Median of per-run peak RSS: `3.37 MiB` (range `3.36` to `4.53 MiB`) for `bliggity 0.3.1` (`-2.68 MiB` / `-44.3%` vs `0.3.0` at `6.05 MiB`) and `13.11 MiB` (range `11.26` to `17.14 MiB`) for `ziggity`.
- Git subprocesses over 10 seconds idle: `0` for `bliggity 0.3.1` and `39` for `ziggity`.
- Own CPU and total CPU over 10 seconds: `0 ms` and `0 ms` for `bliggity 0.3.1`, and `0 ms` and `55.3 ms` for `ziggity`.
