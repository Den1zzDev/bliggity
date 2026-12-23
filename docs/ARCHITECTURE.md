# Architecture

`bliggity` is a single-binary Blood `0.0.20` terminal UI. It combines upstream `ziggity`'s 5-panel Git workflow with in-process Git reads from `maria-rcks/bit`, JSON parsing from `maria-rcks/bh`, and retained-frame rendering from Blood's `pkg/tui`.

## Layer split

```text
+----------------------------------------------------------+
|  src/main.blood         fast --help/--version + services |
+----------------------------------------------------------+
|  src/tui_host.blood     custom pkg/tui loop, OSC 52, tick|
|  src/tui_view.blood     declarative 5-panel + modal view |
+----------------------------------------------------------+
|  src/app.blood          App state, keys, modals, actions |
+----------------------------------------------------------+
|  src/diff.blood         unified diff + raw patch builder |
|  src/worddiff.blood     bounded LCS word highlights      |
|  src/sidebyside.blood   aligned old/new diff rows        |
|  src/filetree.blood     flattened directory tree builder |
|  src/graphlanes.blood   inline DAG lane calculator       |
|  src/donut.blood        Status panel ASCII torus         |
|  src/config.blood       INI loader (trusted paths only)  |
|  src/textmatch.blood    icase, fuzzy, base64, sanitize   |
+--------------------------+-------------------------------+
|  src/git_engine.blood    |  src/prstatus.blood           |
|  reads:  vendor/bit/lib  |  parser: vendor/bh/json.blood |
|  writes: std.sys.Command |  exec:   BLIGGITY_BH / gh     |
+--------------------------+-------------------------------+
```

## Why reads spawn no subprocesses

Upstream `ziggity` shells out to `git` for reads and writes. On this machine it spawns 20 processes on initial load and 38 over 10 seconds idle. `bliggity` vendors `vendor/bit/lib/` (40 files from `maria-rcks/bit`) directly in-process:

- Repository discovery (`lib.open_repo`) and config parsing (`repo.config`).
- Pack and loose object store (`lib.open_store`, `lib.read_object`, `lib.tree_of`, and annotated tag peeling via `peel_to_commit`).
- Loose and packed refs (`lib.list_refs`, `lib.read_ref`, `lib.upstream_of`, and `lib.short_remote`).
- Index versus `HEAD` tree comparison (`lib.compare_index`, `lib.find_renames`) and index versus disk comparison (`lib.compare_disk`).
- Date-ordered commit walk (`walk_commits`), unpushed commit marking (`collect_unpushed`), and ahead and behind counts (`lib.ahead_behind`).
- Stash list from `<common>/logs/refs/stash`.
- Line-level diffs via `lib.diff_lines`, a Blood port of git's `xdiff` (LGPL-2.1-or-later).

Subprocess `git` (via `std.sys.Command` with no shell) handles mutating commands (`add`, `restore`, `commit`, `checkout`, `branch -D`, `merge`, `rebase`, `revert`, `cherry-pick`, `reset`, `stash`, `fetch`, `pull`, `push`, and `git apply`), the full-screen `ctrl+l` `git log --graph` viewer, and `W`-marked `git diff A...B` comparisons.

## Why the custom `pkg/tui` host loop exists

`tui.run` accepts callback closures whose types cannot carry Blood `needs { ... }` effect annotations. `src/tui_host.blood` drives `tui.Runtime<AppMsg>` directly (`rt.poll_host`, `rt.step_bytes`, `rt.render`, and `rt.flush`) in about 80 lines so event handlers can call `needs` effects (`lib.ReadSys`, `lib.StatSys`, `std.sys.Fs`, `std.sys.Process`, `std.sys.Clock`, and `std.tasks.Tasks`), emit OSC 52 clipboard sequences, and redraw immediately on `WAIT_RESIZE` or `WAIT_RESUMED`.

The host loop gates animation strictly:

- When the Status panel donut is visible (no modal, no fullscreen diff, no side-by-side view, and no graph viewer), the loop sets a 66 ms deadline (about 15 FPS).
- In every other state, `base_dl` is `0`, so the process blocks inside `poll` with no periodic wakeups.

## Static musl build pipeline (`build.sh`)

1. `blood build bliggity.main --emit ir` emits LLVM IR shards.
2. `build.sh` strips `@llvm.global_ctors` (as in `maria-rcks/bit/build.sh`) to skip crash-reporter setup on `--version` and startup.
3. Both backends compile shards in parallel with `clang -c -Os -fno-pic -ffunction-sections -fdata-sections -flto=full`.
   - When `/usr/lib/x86_64-linux-musl` exists, `build.sh` links directly with `clang -Os -flto=full -fuse-ld=lld -static -nostdlib -Wl,--gc-sections -Wl,-O2 -Wl,-s -Wl,--build-id=none -Wl,-z,norelro -Wl,-z,noseparate-code`.
   - When system musl is absent and `zig` is installed, `build.sh` runs cross-module LTO with `clang -Os -flto=full -fuse-ld=lld -r -nostdlib` into one ELF object, then links it statically with `zig cc -target x86_64-linux-musl -static -Os -s -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,norelro`.
4. On Linux `x86_64` via the `zig` path, the result is `1,982,704 B` (`1.9 MiB`) with 0 dynamic libraries.

## Known architectural limits

- `MAX_PREVIEW_BLOB_BYTES` (`512 KiB`) and binary extension filtering keep previews small. Disk and untracked files are checked with `stat` before reading. Packed and loose Git blobs are size-checked after `lib.read_object` decompresses them (bounded by `bit`'s `MOST = 256 MiB`).
- `vendor/bit/lib/objects.blood` allocates internal pack-delta caches lazily (`SHELF = 16 MiB`) inside `lib.Store`. `bliggity` closes `lib.Store` when each snapshot or preview finishes.
- `apply_patch_bytes` writes an exclusive `O_CREAT|O_EXCL` `0600` temp file inside `git_dir` (which works in linked worktrees and submodules) instead of streaming stdin to `git apply`.
