# Benchmarks

`bliggity` is benchmarked directly using upstream `ziggity`'s own `docs/bench/bench.py` harness (which compiles `gitshim.c` to count every `git` subprocess, peak parallelism, and child CPU via `wait4`, samples RSS every 5 ms for the first 3 s and 100 ms after, and times 30 `--version` launches).

## Reproducing

```sh
# 1. Build static bliggity
./build.sh

# 2. Clone upstream ziggity at the benchmarked commit and build (needs Zig 0.17.1)
git clone https://github.com/simoarpe/ziggity /tmp/ziggity
git -C /tmp/ziggity checkout e0d7f269afa0fd2df6a10750a8b71ba21502bded
(cd /tmp/ziggity && zig build -Doptimize=ReleaseSafe)

# 3. Run ziggity's own bench.py comparing dist/bliggity vs ziggity
python3 /tmp/ziggity/docs/bench/bench.py \
  --ziggity ./dist/bliggity \
  --lazygit /tmp/ziggity/zig-out/bin/ziggity \
  --repo /tmp/ziggity \
  --reps 3 --window 10 \
  --json docs/bench/results.json
```

Note that `bench.py`'s `--ziggity` slot holds `bliggity` and `--lazygit` holds upstream `ziggity` in that command. Sanitize local paths before committing `results.json`.

## Snapshot

[results.json](results.json) records the 2026-12-23 Linux `x86_64` run comparing the final `bliggity 0.1.0` (`1,979,952 B`, static musl) against `ziggity 0.77.0-dev` (`2,464,360 B`, static `ReleaseSafe`):

- Binary size: `1.9 MiB` (`1,979,952 B`) vs `2.4 MiB` (`2,464,360 B`)
- Dynamic libraries: `0` vs `0`
- Startup median (30 runs): `0.119 ms` vs `0.198 ms`
- Git subprocesses to load repo: `0` vs `20`
- Peak parallel git processes: `0` vs `7`
- Settled RSS (median): `3.14 MiB` vs `13.00 MiB`
- Peak RSS (median of per-run peaks): `5.74 MiB` (`4.59`–`5.89 MiB`) vs `13.00 MiB` (`11.86`–`14.42 MiB`)
- Git subprocesses over 10 s idle: `0` vs `37`
- Own CPU / total CPU over 10 s: `0 ms` / `0 ms` vs `0 ms` / `214.2 ms`
