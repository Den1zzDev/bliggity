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

[results.json](results.json) records the 2026-12-23 Linux `x86_64` run comparing `bliggity 0.1.0` (`1,982,704 B`, static musl) against `ziggity 0.77.0-dev` (`2,464,360 B`, static `ReleaseSafe`).

On the local Linux `x86_64` build with Blood `0.0.22`, `bliggity` is `2,442,008 B` (`2.33 MiB`, `+50,984 B` vs Blood `0.0.20` `v0.2.0` at `2,391,024 B`, and `+459,304 B` / `+23.2%` vs `0.1.0`) with 0 dynamic libraries. On the `bliggity` checkout (`v0.2.0`/Blood `0.0.20`), `--version` startup was `0.091 ms` to `0.159 ms` median across 30 Python `subprocess.run` runs and settled/peak RSS was `3.46 MiB` (`0.1.0` was `3.14 MiB` settled / `4.88 MiB` peak on the `ziggity` repo), with `0` `git` subprocesses on load and over 10s idle (`0.0 ms` CPU). A fresh `bench.py` run on the `ziggity` repo has not been committed yet, and no macOS benchmarks exist because the maintainer does not own a Mac.

- Binary size (`0.1.0` snapshot): `1.9 MiB` (`1,982,704 B`) for `bliggity` and `2.4 MiB` (`2,464,360 B`) for `ziggity`.
- Dynamic libraries: `0` for both.
- Median startup across 30 runs (`0.1.0` snapshot): `0.130 ms` for `bliggity` and `0.189 ms` for `ziggity`.
- Git subprocesses to load repository (`0.1.0` snapshot): `0` for `bliggity` and `20` for `ziggity`.
- Peak parallel git processes (`0.1.0` snapshot): `0` for `bliggity` and `6` for `ziggity`.
- Settled median RSS (`0.1.0` snapshot): `3.14 MiB` for `bliggity` and `13.18 MiB` for `ziggity`.
- Median of per-run peak RSS (`0.1.0` snapshot): `4.88 MiB` (range `3.98` to `8.44 MiB`) for `bliggity` and `15.12 MiB` (range `13.23` to `16.90 MiB`) for `ziggity`.
- Git subprocesses over 10 seconds idle (`0.1.0` snapshot): `0` for `bliggity` and `38` for `ziggity`.
- Own CPU and total CPU over 10 seconds (`0.1.0` snapshot): `0 ms` and `0 ms` for `bliggity`, and `0 ms` and `195.1 ms` for `ziggity`.
