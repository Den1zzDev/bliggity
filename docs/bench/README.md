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

[results.json](results.json) records the 2026-12-25 Linux `x86_64` run comparing `bliggity 0.2.0` (Blood `0.0.22`, `2,442,008 B`, static musl) against `ziggity 0.77.0-dev` (`2,464,360 B`, static `ReleaseSafe`, byte-identical to the `0.1.0` baseline). No macOS benchmarks exist because the maintainer does not own a Mac.

- Binary size: `2.33 MiB` (`2,442,008 B`) for `bliggity 0.2.0` (`+459,304 B` / `+23.2%` vs `0.1.0` at `1,982,704 B`, `+50,984 B` vs Blood `0.0.20` at `2,391,024 B`) and `2.35 MiB` (`2,464,360 B`) for `ziggity`.
- Dynamic libraries: `0` for both.
- Median startup across 30 runs: `0.109 ms` (min `0.101 ms`, p90 `0.114 ms`) for `bliggity 0.2.0` (`0.130 ms` in `0.1.0`) and `0.171 ms` (min `0.162 ms`, p90 `0.197 ms`) for `ziggity`.
- Git subprocesses to load repository: `0` for `bliggity 0.2.0` and `20` for `ziggity`.
- Peak parallel git processes: `0` for `bliggity 0.2.0` and `6` for `ziggity`.
- Settled median RSS: `3.86 MiB` (range `3.86` to `3.87 MiB`) for `bliggity 0.2.0` (`+0.72 MiB` / `+22.9%` vs `0.1.0` at `3.14 MiB`) and `11.82 MiB` (range `11.81` to `11.96 MiB`) for `ziggity`.
- Median of per-run peak RSS: `7.39 MiB` (range `6.69` to `8.16 MiB`) for `bliggity 0.2.0` (`+2.51 MiB` / `+51.4%` vs `0.1.0` at `4.88 MiB`) and `11.82 MiB` (range `11.81` to `11.96 MiB`) for `ziggity`.
- Git subprocesses over 10 seconds idle: `0` for `bliggity 0.2.0` and `34` for `ziggity`.
- Own CPU and total CPU over 10 seconds: `0 ms` and `0 ms` for `bliggity 0.2.0`, and `0 ms` and `168.9 ms` for `ziggity`.
