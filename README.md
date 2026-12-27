# bliggity

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood) `0.0.25`. It embeds two Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories):

- [maria-rcks/bit](https://github.com/maria-rcks/bit) (`vendor/bit/lib/`) runs Git reads in-process: repository discovery, the object store, packed and loose refs, the index, status diffs, rename detection, commit history, ahead and behind counts, and `xdiff` line diffing with 0 `git` subprocess forks on load or while idle.
- [maria-rcks/bh](https://github.com/maria-rcks/bh) (`vendor/bh/json.blood`) parses GitHub and git.cafe pull request JSON output in pure Blood.

Both Blood and `bliggity` are pre-1.0 software. `bliggity` spawns `git` for mutating commands, network operations, the full-screen `ctrl+l` graph viewer (`git log --graph`), and `W`-marked branch comparisons (`git diff A...B`). Since `0.2.0` and expanded in `0.3.0`, all of those operations run on a background worker thread so navigation stays responsive.

> `bliggity` is an independent unofficial fork. It is not affiliated with, endorsed by, or sponsored by Simone Arpe (`ziggity`), `maria-rcks`, or the Blood maintainers.

[![License: GPL-2.0-only](https://img.shields.io/badge/License-GPL--2.0--only-blue.svg)](LICENSE)

## What is new in 0.3.1

- **Upgraded to Blood `0.0.25`:** bumped `package.blood`, all 6 locked `pkg/tui` packages (`0d07ddcf8972` → `427981f4d5a5`), and `.github/actions/setup-blood/action.yml` (adding `~/.cache/blood/v1/pkgs` caching). Median per-run peak RSS dropped to **`3.37 MiB`** (below `0.1.0`'s `4.88 MiB`) and settled RSS dropped to **`3.36 MiB`**, with static binary size at **`2,046,672 B` (`1.95 MiB`)**. Picks up Blood `0.0.23`–`0.0.25` fixes including the triangular pair loop miscompile fix from `0.0.22`.

## What is new in 0.3.0

- **Smaller, faster static binary:** direct `ld.lld` full-LTO linking (`--icf=all`, `MachineOutliner`, `MergeFunctions`), `.blood_blame` string blanking (keeping traps intact), section stripping, and trimming unused `git`/`regex`/`diff`/`walk` deps cut the static musl binary from `2,442,008 B` (`2.33 MiB`) to **`2,039,680 B` (`1.95 MiB`, `-16.5%`)**, peak RSS from `7.39 MiB` to **`6.05 MiB` (`-18.1%`)**, settled RSS from `3.86 MiB` to **`3.71 MiB`**, `--version` startup to **`0.098 ms`**, and PTY first-frame load latency from `3.93 ms` to **`2.58 ms` (`-34.4%`)**.
- **Correctness fixes:** merge-base-aware `collect_unpushed` on diverged branches, `shift+`/`s-` enforced against `MOD_SHIFT`, staging-mode drag-to-copy (soft-wrap and wide-glyph aware), `command_exists` exec-bit/broken-symlink checks, CRLF/mixed-EOL preservation in conflict resolution, in-process `config.log_order`, first-parent linear check for interactive rebase, `expected_gen` / `repo_gen` guards against clobbering edits or leaking state on `ctrl+r`, and single-line reverse patches on staged new files.
- **Security & robustness hardening:** raw-byte `O_NOFOLLOW` `unlink_repo_file_nofollow`, shell-free `gh auth login --with-token` + `gh auth setup-git`, `EEXIST` retry loop in `write_private_temp`, bounded `read_regular_file_nofollow` on reflog/stashes/config/AI instructions/rebase `done`, raw `Vec<u8>` conflict/`file_map` keys, and `read_blob_capped` pre-decompression caps in `vendor/bit`.
- **Non-blocking mutations & hooks:** `prepare-commit-msg`, `git add -A`, checkout, branch create/delete, remote/tag mutations, stash ops, `W` branch diffs, and `ctrl+l` graph loading run on the background worker.
- **UX & CLI polish:** `bliggity [PATH]` and `-C PATH`, dynamic Help overlay (`?`) reflecting remaps and custom commands, `CommandLogEntry.output` preview + `enter` viewer, per-lane DAG colors, `PrState`-colored PR badges, responsive modals, `RecentRepos` scrolling, nested `.gitignore` / `.git/info/exclude` / `core.excludesFile` / `!negation` with `+` truncation notice, `-u` set-upstream push prompt, uppercase `Y`/`N` confirms, OSC 52 size cap + `$TMUX`/`$STY` passthrough, and atomic XDG recent-repos storage.
- **CI & tests:** reusable `.github/actions/setup-blood` action with caching, pinned `ubuntu-24.04` runners, `aarch64-apple-darwin` IR smoke check, and 26 tests including a 17-part regression suite verified by mutation probes.

See [docs/features.md](docs/features.md) for panel-by-panel status and remaining gaps, and [CHANGELOG.md](CHANGELOG.md) for the full list of changes.

## Install

Prebuilt Linux `x86_64` packages ship for Arch, Debian/Ubuntu, RPM distributions, and portable `.tar.gz`. Windows packages are not available yet.

### Arch Linux (AUR)

[![AUR version](https://img.shields.io/aur/version/bliggity-bin)](https://aur.archlinux.org/packages/bliggity-bin)

The community-maintained [`bliggity-bin`](https://aur.archlinux.org/packages/bliggity-bin) AUR package (not published by this repository) installs the static release binary, man page, and license files:

```sh
paru -S bliggity-bin
```

Use any other AUR helper (such as `yay`) or clone the AUR repository and run `makepkg -si`.

### Arch Linux (`.pkg.tar.zst`)

```sh
sudo pacman -U bliggity-0.3.1-1-x86_64.pkg.tar.zst
```

### Debian and Ubuntu (`.deb`)

```sh
sudo apt install ./bliggity_0.3.1-1_amd64.deb
```

### Fedora, RHEL, and openSUSE (`.rpm`)

```sh
sudo dnf install ./bliggity-0.3.1-1.x86_64.rpm
```

### Portable tarball or local install

```sh
./scripts/install.sh
```

`scripts/install.sh` builds `dist/bliggity` if missing and installs the binary, man page (`man bliggity`), docs, and license files under `~/.local`. Pass `--prefix /usr/local` for a system-wide install, or `--from-release v0.3.1` on Linux `x86_64` to download and SHA-256-verify the release tarball.

### macOS (theoretical, untested)

`bliggity` should compile and run on macOS arm64 (macOS 15+) when built from source using `./build.sh` (`blood build bliggity.main`). It uses target-gated `_NSGetExecutablePath` (LLVM IR verified for `aarch64-apple-darwin`) for interactive rebase helpers, `open` for browser links, Blood's target-aware `std.os` flags, and BSD-safe `scripts/install.sh` and `scripts/verify.sh` helpers. Note that `vendor/bit/lib/repo.blood` expects Command Line Tools and bails out when `/var/db/xcode_select_link` points to full `Xcode.app`.

No prebuilt macOS binaries are published, and **the maintainer does not own a Mac and has no way to test macOS builds**. If you run it on a Mac, please report build or runtime issues.

### Build from source and package

Install these tools first:

- Blood `0.0.25` (selected automatically by `toolchain: "0.0.25"` in `package.blood`)
- Clang `16` or later and `lld` (Xcode Command Line Tools on macOS)
- On Linux: `musl` (`/usr/lib/x86_64-linux-musl`) or `zig` (for its bundled `x86_64-linux-musl` libc)
- `git` on `PATH` (for mutating commands, network commands, `ctrl+l` graph, `W` diff, and tests)
- Optional: `gh` for GitHub login and PR badges, `cafe` for git.cafe login and PR badges, and an AI filter command for `ai.command`

Build, verify, package, and run inside any Git repository:

```sh
git clone https://github.com/Den1zzDev/bliggity.git
cd bliggity
./scripts/verify.sh
./scripts/build-packages.sh
./dist/bliggity
```

On Linux, `scripts/build-packages.sh` writes `bliggity-0.3.1-linux-x86_64.tar.gz`, `bliggity_0.3.1-1_amd64.deb`, `bliggity-0.3.1-1.x86_64.rpm`, `bliggity-0.3.1-1-x86_64.pkg.tar.zst`, and `SHA256SUMS.txt` into `dist/packages/`. GitHub release assets are built natively on Ubuntu, Fedora, and Arch containers by `.github/workflows/release.yml`.

Press `?` inside the app for the searchable keybindings overlay. Press `@` for the command log, which starts at `0 git subprocesses spawned!`. Press `q` to quit.

## Essential keybindings

| Key | Action |
| --- | --- |
| `1` through `5` | Focus Status (rotating ASCII donut), Files, Branches, Commits, or Stash |
| `j` / `k` / arrows | Move selection or scroll |
| `h` / `l` | Cycle side panels |
| `tab` | Toggle focus between the side panel and Diff |
| `z` / `\|` | Maximize Diff or open side-by-side diff with word highlights |
| `space` | Stage/unstage, checkout branch/tag, apply stash, or open conflict menu |
| `a` / `c` / `A` / `w` / `d` | Stage all, commit, amend (full message prefill), commit `--no-verify`, or discard |
| `enter` | Line/hunk staging view, conflict block resolver, or preview |
| `/` / `` ` `` | Live UTF-8 file filter or toggle flat/tree view |
| `e` / `i` / `g` / `t` / `T` | Editor, interactive rebase plan, reset, revert, tag |
| `m` / `ctrl+l` | Operation continue/abort menu or conflict menu / commit graph viewer |
| `ctrl+z` / `ctrl+y` | Reflog undo picker / redo |
| `f` / `p` / `P` | Fetch, pull, or push (offers `--force-with-lease` on rejection) |
| `L` / `o` | Login menu for GitHub or git.cafe / open branch PR in browser |
| `y` / `@` / `?` / `R` / `q` | OSC 52 yank, command log, help, refresh via `bit`, quit |

See [docs/keybindings.md](docs/keybindings.md) for the full table, including modals and mouse actions.

## Authentication

Press `L` when the repository has a GitHub (`github.com`, `*.ghe.com`) or git.cafe (`git.cafe`, `*.git.cafe`) remote:

- **GitHub**: `gh auth login --web` plus `gh auth setup-git`.
- **git.cafe**: `cafe auth login` plus `cafe auth http setup` (PR badges use `cafe api`).
- **Personal access token**: masked input piped to `gh auth login --with-token` when `gh` is available, otherwise stored via `git credential approve` on stdin. Never written to `.git/config`, INI files, command logs, or argv.

See [docs/AUTH.md](docs/AUTH.md) for details and upstream references studied.

## Configuration

`bliggity` reads INI from `BLIGGITY_CONFIG` (or `ZIGGITY_CONFIG`) and `<git_dir>/{ziggity,bliggity}.ini`, never `.ziggity.ini` in the working tree. See [docs/configuration.md](docs/configuration.md) for every setting, alias, key remap, custom command, editor preset, AI command, color, and staging split mode.

## Benchmark and performance identity

The [0.3.1 benchmark snapshot](docs/bench/results.json) was produced by upstream `ziggity`'s `docs/bench/bench.py` (`--reps 3 --window 10`) on the `ziggity` repository at `e0d7f269`, comparing `bliggity 0.3.1` (Blood `0.0.25`) against the byte-identical `ziggity 0.77.0-dev` binary from earlier baselines:

| Metric | `bliggity 0.3.1` (`0.0.25`) | `bliggity 0.3.0` (`0.0.22`) | `bliggity 0.2.0` (`0.0.22`) | `ziggity 0.77.0-dev` |
| --- | ---: | ---: | ---: | ---: |
| Binary size | `1.95 MiB` (`2,046,672 B`) | `1.95 MiB` (`2,039,680 B`) | `2.33 MiB` (`2,442,008 B`) | `2.35 MiB` (`2,464,360 B`) |
| Dynamic libraries linked | 0 (static musl) | 0 (static musl) | 0 (static musl) | 0 (static) |
| Process startup (median of 30) | `0.117 ms` | `0.098 ms` | `0.109 ms` | `0.192 ms` |
| Git subprocesses to load repository | 0 | 0 | 0 | 20 |
| Resident memory once settled | `3.36 MiB` | `3.71 MiB` | `3.86 MiB` | `13.11 MiB` |
| Peak resident memory (median of 3 runs) | `3.37 MiB` | `6.05 MiB` | `7.39 MiB` | `13.11 MiB` |
| Git subprocesses over 10 seconds idle | 0 | 0 | 0 | 39 |
| Total CPU including git children over 10s idle | `0 ms` | `0 ms` | `0 ms` | `55.3 ms` |

`bliggity 0.3.1` (Blood `0.0.25`) stays `16.9%` smaller than `ziggity 0.77.0-dev` (`-417,688 B`), cuts settled RSS to **`3.36 MiB`** and median per-run peak RSS to **`3.37 MiB`** (down from `6.05 MiB` in `0.3.0` and `7.39 MiB` in `0.2.0`), and keeps `0` `git` subprocesses and `0 ms` CPU while idle.

Reproduce with [docs/bench/README.md](docs/bench/README.md).

## Documentation index

- [Architecture](docs/ARCHITECTURE.md): module layout, `maria-rcks/bit` and `maria-rcks/bh` integration, custom `pkg/tui` host loop, background worker, macOS notes, and static musl build pipeline.
- [Comparison with upstream ziggity](docs/comparison.md): speed, memory, architecture, and remaining functionality.
- [Features](docs/features.md): panel-by-panel status and remaining gaps.
- [Keybindings](docs/keybindings.md): keyboard, modal, mouse, and remap bindings.
- [Configuration](docs/configuration.md): INI settings and aliases.
- [Authentication](docs/AUTH.md): GitHub and git.cafe login and PR badges.
- [Benchmarks](docs/bench/README.md): benchmark reproduction steps and snapshot summary.
- [Changelog](CHANGELOG.md): release history.
- [Contributing](CONTRIBUTING.md): local setup, `./scripts/verify.sh`, rules, and pull request workflow.
- [Security](SECURITY.md): vulnerability reporting, config trust rules, credentials, and known gaps.
- [Origins](ORIGINS.md) and [Third-party licenses](THIRD_PARTY_LICENSES.md): exact upstream commits and license texts.
- [Agent guide](AGENTS.md): repository map and enforced rules.
- [Code of conduct](CODE_OF_CONDUCT.md): Contributor Covenant v2.1.

## Transparency and license

Most of the initial code and documentation came from AI coding agents working under maintainer direction. Contributions written by hand, assisted by AI, or generated by coding agents are all accepted. State which tool or model you used in each pull request per [CONTRIBUTING.md](CONTRIBUTING.md).

`bliggity` uses GPL-2.0-only because it vendors library code from `maria-rcks/bit` (GPL-2.0-only). Upstream `ziggity` (MIT), `bh` (MIT), and `bit`'s transitive licenses (LGPL-2.1-or-later, MIT, and Unicode) are stored under `vendor/`. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
