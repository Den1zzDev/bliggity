# bliggity

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood) `0.0.22`. It embeds two Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories):

- [maria-rcks/bit](https://github.com/maria-rcks/bit) (`vendor/bit/lib/`) runs Git reads in-process: repository discovery, the object store, packed and loose refs, the index, status diffs, rename detection, commit history, ahead and behind counts, and `xdiff` line diffing with 0 `git` subprocess forks on load or while idle.
- [maria-rcks/bh](https://github.com/maria-rcks/bh) (`vendor/bh/json.blood`) parses GitHub and git.cafe pull request JSON output in pure Blood.

Both Blood and `bliggity` are pre-1.0 software. `bliggity` spawns `git` for mutating commands, network operations, the full-screen `ctrl+l` graph viewer (`git log --graph`), and `W`-marked branch comparisons (`git diff A...B`). In `0.2.0`, those operations run on a background worker thread so navigation stays responsive.

> `bliggity` is an independent unofficial fork. It is not affiliated with, endorsed by, or sponsored by Simone Arpe (`ziggity`), `maria-rcks`, or the Blood maintainers.

[![License: GPL-2.0-only](https://img.shields.io/badge/License-GPL--2.0--only-blue.svg)](LICENSE)

## What is new in 0.2.0

- **Interactive rebase execution:** plan `pick`, `reword`, `edit`, `squash`, `fixup`, and `drop`, reorder with `ctrl+j`/`ctrl+k`, edit reword messages in a multiline dialog, and run through hidden pure-Blood sequence and commit editor helpers. The operation menu (`m`) continues, skips, or aborts merge, rebase, cherry-pick, and revert, and resets bisect.
- **Per-block conflict resolver:** press `enter` on a conflicted file to walk conflict blocks with `o`/`t`/`b`/`B`/`u` and auto-stage when the last block resolves. Press `space` for whole-file ours, theirs, or mark-resolved.
- **Non-blocking operations:** fetch, pull, push, merge, rebase, cherry-pick, revert, reset, commit, rebase plans, custom commands, AI drafts, PR queries, and auth commands run on a worker thread and wake the UI through `WakeChannel`.
- **Undo and amend:** `ctrl+z` opens a HEAD reflog picker with confirmation, `ctrl+y` redoes, amend (`A`) prefills the full commit message and trailers and runs `prepare-commit-msg` when enabled, and `w` commits with `--no-verify`.
- **UTF-8, paste, and raw paths:** text fields support Unicode cursor editing and bracketed paste. Non-UTF-8 paths pass to Git through `--pathspec-from-file --pathspec-file-nul` `0600` temp files or raw unlink.
- **Remote and tag actions:** add, edit, remove, and fetch remotes; create, checkout, delete, and push tags; tag from Commits; checkout a commit detached; and open PR or forge compare pages (`o`/`G`).
- **GitHub and git.cafe login (`L`):** delegates to `gh` and `cafe` CLI login plus Git credential helper setup, with a masked token fallback piped via stdin to `gh auth login --with-token` or `git credential approve`. PR badges load lazily when Branches opens. See [docs/AUTH.md](docs/AUTH.md).
- **Clean terminal suspend:** interactive editors and login CLIs close `terminal.Host` (restoring cooked termios and exiting alt screen, mouse, and Kitty keyboard modes) and run with `own_group: false` before reopening the TUI.
- **Mouse and config:** click-to-focus, row selection, tree collapse, split-staging cursor placement, and drag-to-copy via OSC 52. Wired `staging_split`, `editor_command`/presets, `command.<key>`, `key.<action>`, `commit_graph_scope`, opt-in `auto_fetch_ms`, `pr_status`, and optional AI commit drafts.
- **Theoretical macOS support:** target-gated `_NSGetExecutablePath` (`DarwinExeSys`), `open` browser launch, `blood build` path in `build.sh`, BSD-safe `install.sh`, and `otool -L` / `stat -f%z` in `verify.sh`. Untested because the maintainer does not own a Mac and has no way to test it.

See [docs/features.md](docs/features.md) for panel-by-panel status and remaining gaps.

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
sudo pacman -U bliggity-0.2.0-1-x86_64.pkg.tar.zst
```

### Debian and Ubuntu (`.deb`)

```sh
sudo apt install ./bliggity_0.2.0-1_amd64.deb
```

### Fedora, RHEL, and openSUSE (`.rpm`)

```sh
sudo dnf install ./bliggity-0.2.0-1.x86_64.rpm
```

### Portable tarball or local install

```sh
./scripts/install.sh
```

`scripts/install.sh` builds `dist/bliggity` if missing and installs the binary, man page (`man bliggity`), docs, and license files under `~/.local`. Pass `--prefix /usr/local` for a system-wide install, or `--from-release v0.2.0` on Linux `x86_64` to download and SHA-256-verify the release tarball.

### macOS (theoretical, untested)

`bliggity` should compile and run on macOS arm64 (macOS 15+) when built from source using `./build.sh` (`blood build bliggity.main`). It uses target-gated `_NSGetExecutablePath` (LLVM IR verified for `aarch64-apple-darwin`) for interactive rebase helpers, `open` for browser links, Blood's target-aware `std.os` flags, and BSD-safe `scripts/install.sh` and `scripts/verify.sh` helpers. Note that `vendor/bit/lib/repo.blood` expects Command Line Tools and bails out when `/var/db/xcode_select_link` points to full `Xcode.app`.

No prebuilt macOS binaries are published, and **the maintainer does not own a Mac and has no way to test macOS builds**. If you run it on a Mac, please report build or runtime issues.

### Build from source and package

Install these tools first:

- Blood `0.0.22` (selected automatically by `toolchain: "0.0.22"` in `package.blood`)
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

On Linux, `scripts/build-packages.sh` writes `bliggity-0.2.0-linux-x86_64.tar.gz`, `bliggity_0.2.0-1_amd64.deb`, `bliggity-0.2.0-1.x86_64.rpm`, `bliggity-0.2.0-1-x86_64.pkg.tar.zst`, and `SHA256SUMS.txt` into `dist/packages/`. GitHub release assets are built natively on Ubuntu, Fedora, and Arch containers by `.github/workflows/release.yml`.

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

The [0.2.0 benchmark snapshot](docs/bench/results.json) was produced by upstream `ziggity`'s `docs/bench/bench.py` (`--reps 3 --window 10`) on the `ziggity` repository at `e0d7f269`, comparing `bliggity 0.2.0` (Blood `0.0.22`) against the byte-identical `ziggity 0.77.0-dev` binary from the `0.1.0` baseline:

| Metric | `bliggity 0.2.0` | `bliggity 0.1.0` | `ziggity 0.77.0-dev` |
| --- | ---: | ---: | ---: |
| Binary size | `2.33 MiB` (`2,442,008 B`) | `1.89 MiB` (`1,982,704 B`) | `2.35 MiB` (`2,464,360 B`) |
| Dynamic libraries linked | 0 (static musl) | 0 (static musl) | 0 (static) |
| Process startup (median of 30) | `0.109 ms` | `0.130 ms` | `0.171 ms` |
| Git subprocesses to load repository | 0 | 0 | 20 |
| Resident memory once settled | `3.86 MiB` | `3.14 MiB` | `11.82 MiB` |
| Peak resident memory (median of 3 runs) | `7.39 MiB` | `4.88 MiB` | `11.82 MiB` |
| Git subprocesses over 10 seconds idle | 0 | 0 | 34 |
| Total CPU including git children over 10s idle | `0 ms` | `0 ms` | `168.9 ms` |

`bliggity 0.2.0` keeps `0` `git` subprocesses on load and during idle (`0 ms` CPU) because PR badges are lazy and `auto_fetch_ms` defaults to `0`, and `--version` startup improved (`0.130 ms` to `0.109 ms`). Binary size (`+459,304 B`, `+23.2%`), settled RSS (`+0.72 MiB`, `+22.9%`), and peak RSS (`+2.51 MiB`, `+51.4%`) regressed versus `0.1.0` after adding interactive rebase, conflicts, background worker channels, auth, UTF-8 editing, mouse, and Blood `0.0.22`; `bliggity` remains smaller and lower-memory than `ziggity 0.77.0-dev`.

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
