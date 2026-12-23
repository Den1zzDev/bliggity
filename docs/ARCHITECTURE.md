# Architecture

`bliggity` is a single-binary Blood (`0.0.20`) terminal UI that pairs upstream `ziggity`'s 5-panel Git workflow with in-process Git reading from `maria-rcks/bit`, JSON parsing from `maria-rcks/bh`, and retained-frame rendering from Blood's `pkg/tui`.

## Layer split

```text
┌──────────────────────────────────────────────────────────┐
│  src/main.blood         fast --help/--version + services │
├──────────────────────────────────────────────────────────┤
│  src/tui_host.blood     custom pkg/tui loop, OSC 52, tick│
│  src/tui_view.blood     declarative 5-panel + modal view │
├──────────────────────────────────────────────────────────┤
│  src/app.blood          App state, keys, modals, actions │
├──────────────────────────────────────────────────────────┤
│  src/diff.blood         unified diff + patch builder     │
│  src/worddiff.blood     bounded LCS word highlights      │
│  src/sidebyside.blood   aligned old/new diff rows        │
│  src/filetree.blood     collapsible directory tree       │
│  src/graphlanes.blood   inline DAG lane calculator       │
│  src/donut.blood        Status panel ASCII torus         │
│  src/config.blood       INI loader (trusted paths only)  │
│  src/textmatch.blood    icase, fuzzy, base64, sanitize   │
├──────────────────────────┬───────────────────────────────┤
│  src/git_engine.blood    │  src/prstatus.blood           │
│  reads:  vendor/bit/lib  │  parser: vendor/bh/json.blood │
│  writes: std.sys.Command │  exec:   BLIGGITY_BH / gh     │
└──────────────────────────┴───────────────────────────────┘
```

## Why reads are 0-subprocess

Upstream `ziggity` shells out to `git` for both reads and writes (~20 processes on initial load, ~38 over 10 s idle). `bliggity` vendors `vendor/bit/lib/` (40 files from `maria-rcks/bit`) directly in-process:

- Repository discovery (`lib.open_repo`) and config parsing (`repo.config`).
- Pack + loose object store (`lib.open_store`, `lib.read_object`, `lib.tree_of`).
- Loose and packed refs (`lib.list_refs`, `lib.read_ref`, `lib.upstream_of`, `lib.short_remote`).
- Index vs `HEAD` tree comparison (`lib.compare_index`, `lib.find_renames`) and index vs disk comparison (`lib.compare_disk`).
- Date-ordered commit walk (`walk_commits`), unpushed commit marking (`collect_unpushed`), and ahead/behind counts (`lib.ahead_behind`).
- Stash list from `<common>/logs/refs/stash`.
- Line-level diffs via `lib.diff_lines` (a Blood port of git's `xdiff`).

Only mutating commands (`add`, `restore`, `commit`, `checkout`, `branch`, `merge`, `rebase`, `revert`, `cherry-pick`, `reset`, `stash`, `fetch`, `pull`, `push`, `git apply`) and full-screen `git log --graph` invoke system `git` through `std.sys.Command` without a shell.

## Why the custom `pkg/tui` host loop exists

`tui.run` takes callback closures whose types cannot carry Blood `needs { ... }` effect annotations. `src/tui_host.blood` drives `tui.Runtime<AppMsg>` directly (`rt.poll_host`, `rt.step_bytes`, `rt.render`, `rt.flush`) in ~70 lines so event handlers can call `needs` effects (`lib.ReadSys`, `lib.StatSys`, `std.sys.Fs`, `std.sys.Process`, `std.tasks.Tasks`) cleanly.

The host loop also gates animation strictly:

- When the Status panel donut is visible (no modal, no fullscreen diff, no side-by-side, no graph viewer), the loop sets a ~66 ms deadline (~15 FPS).
- In every other state, `base_dl = 0` — the process blocks inside `poll` with zero periodic wakeups and zero CPU burned.

## Static musl LTO build pipeline (`build.sh`)

1. `blood build bliggity.main --emit ir` emits LLVM IR shards.
2. `@llvm.global_ctors` is stripped (mirroring `maria-rcks/bit/build.sh`) to avoid crash-reporter setup on `--version` / startup.
3. Each shard compiles in parallel with `clang -c -Os -fno-pic -ffunction-sections -fdata-sections -flto=full`.
4. `clang -Os -flto=full -fuse-ld=lld -r -nostdlib` performs cross-module LTO into one native ELF object.
5. `zig cc -target x86_64-linux-musl -static -Os -s -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,norelro` (or system musl when `/usr/lib/x86_64-linux-musl` exists) produces a standalone static binary (`1,944,304 B`, `0` dynamic libs).

## Known architectural limits

- `MAX_PREVIEW_BLOB_BYTES` (`512 KiB`) and binary extension filtering keep diff previews fast and RAM flat, though `load_commit_diff_in_process` checks decompressed blob size after `lib.read_object` returns.
- `vendor/bit/lib/objects.blood` keeps internal pack-delta caches bounded (`SHELF = 16 MiB`, allocated lazily) inside `lib.Store`, closed immediately when each snapshot or preview finishes.
- `apply_patch` writes a temp patch file to `<repo_root>/.git/.bliggity_patch.tmp` instead of streaming stdin to `git apply`.
