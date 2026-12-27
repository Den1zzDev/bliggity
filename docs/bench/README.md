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

[results.json](results.json) records the 2026-12-27 Linux `x86_64` run comparing `bliggity 0.3.0` (Blood `0.0.22`, `2,039,680 B`, static musl) against `ziggity 0.77.0-dev` (`2,464,360 B`, static `ReleaseSafe`, byte-identical to the `0.1.0` and `0.2.0` baselines). No macOS benchmarks exist because the maintainer does not own a Mac.

- Binary size: `1.95 MiB` (`2,039,680 B`) for `bliggity 0.3.0` (`-402,328 B` / `-16.5%` vs `0.2.0` at `2,442,008 B`, `-424,680 B` / `-17.2%` vs `ziggity` at `2,464,360 B`, `+56,976 B` vs `0.1.0` at `1,982,704 B`).
- Dynamic libraries: `0` for both.
- Median startup across 30 runs: `0.098 ms` (min `0.091 ms`, p90 `0.120 ms`) for `bliggity 0.3.0` (`0.109 ms` in `0.2.0`, `0.130 ms` in `0.1.0`) and `0.173 ms` (min `0.159 ms`, p90 `0.202 ms`) for `ziggity`.
- Git subprocesses to load repository: `0` for `bliggity 0.3.0` and `20` for `ziggity`.
- Peak parallel git processes: `0` for `bliggity 0.3.0` and `6` for `ziggity`.
- Settled median RSS: `3.71 MiB` (range `3.70` to `3.71 MiB`) for `bliggity 0.3.0` (`-0.15 MiB` vs `0.2.0` at `3.86 MiB`) and `11.88 MiB` (range `11.82` to `13.90 MiB`) for `ziggity`.
- Median of per-run peak RSS: `6.05 MiB` (range `4.73` to `7.02 MiB`) for `bliggity 0.3.0` (`-1.34 MiB` / `-18.1%` vs `0.2.0` at `7.39 MiB`) and `13.25 MiB` (range `11.82` to `15.21 MiB`) for `ziggity`.
- Git subprocesses over 10 seconds idle: `0` for `bliggity 0.3.0` and `38` for `ziggity`.
- Own CPU and total CPU over 10 seconds: `0 ms` and `0 ms` for `bliggity 0.3.0`, and `0 ms` and `171.9 ms` for `ziggity`.
