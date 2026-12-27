# Architecture

`bliggity` is a single-binary Blood `0.0.25` terminal UI. It combines upstream `ziggity`'s 5-panel Git workflow with in-process Git reads from `maria-rcks/bit`, JSON parsing from `maria-rcks/bh`, and retained-frame rendering from Blood's `pkg/tui`. All application code is pure Blood, and `0.3.0` trimmed unused `git`, `regex`, `diff`, and `walk` dependencies from `package.blood` (leaving `tui` and its 5 transitive `pkg/tui` packages).

## Layer split

```text
+-----------------------------------------------------------+
|  src/main.blood          help/version + editor helpers    |
+-----------------------------------------------------------+
|  src/tui_host.blood      custom pkg/tui host loop, worker |
|  src/tui_view.blood      declarative 5-panel + modal view |
+-----------------------------------------------------------+
|  src/app.blood           App state, keys, modals, actions |
|  src/input.blood         UTF-8 text editing + paste       |
|  src/keymap.blood        key-spec + action remaps         |
|  src/layout.blood        shared terminal layout for mouse |
|  src/mouse.blood         click-focus, row select, copy    |
|  src/conflict.blood      conflict marker parser/resolver  |
|  src/editor.blood        editor preset/template resolver  |
|  src/ai.blood            optional AI draft filter         |
+-----------------------------------------------------------+
|  src/background.blood    BgJob/BgResult, worker loop      |
+-----------------------------------------------------------+
|  src/auth.blood          forge detection, login, PR jobs  |
|  src/prstatus.blood      gh/cafe PR JSON parsing via bh   |
+-----------------------------------------------------------+
|  src/diff.blood          unified diff + raw patch builder |
|  src/worddiff.blood      bounded LCS word highlights      |
|  src/sidebyside.blood    aligned old/new diff rows        |
|  src/filetree.blood      flattened directory tree builder |
|  src/graphlanes.blood    inline DAG lane calculator       |
|  src/donut.blood         Status panel ASCII torus         |
|  src/config.blood        INI loader (trusted paths only)  |
|  src/textmatch.blood     icase, fuzzy, base64, sanitize   |
+--------------------------+--------------------------------+
|  src/git_engine.blood    |  reads:  vendor/bit/lib        |
|  writes: std.sys.Command |  JSON:   vendor/bh/json.blood  |
+--------------------------+--------------------------------+
```

## Why reads spawn no subprocesses

Upstream `ziggity` shells out to `git` for reads and writes. On the benchmark machine it spawned 20 processes on initial load and 38 over 10 seconds idle. `bliggity` vendors `vendor/bit/lib/` (26 `namespace lib` files from `maria-rcks/bit`) directly in-process:

- Repository discovery (`lib.open_repo`) and config parsing (`repo.config`).
- Pack and loose object store (`lib.open_store`, `lib.read_object`, `lib.tree_of`, and annotated tag peeling via `peel_to_commit`).
- Loose and packed refs (`lib.list_refs`, `lib.read_ref`, `lib.upstream_of`, and `lib.short_remote`).
- Index versus `HEAD` tree comparison (`lib.compare_index`, `lib.find_renames`) and index versus disk comparison (`lib.compare_disk`).
- Date-, author-date-, or Kahn topological-ordered commit walk (`walk_commits`, honoring `config.log_order`), merge-base-aware unpushed commit marking (`collect_unpushed` with bounded upstream-reachable stop set), and ahead and behind counts (`lib.ahead_behind`) using a single hoisted `lib.open_history(repo)` handle per refresh.
- Stash list from `<common>/logs/refs/stash` (bounded `read_regular_file_nofollow`).
- Line-level diffs via `lib.diff_lines`, a Blood port of git's `xdiff` (LGPL-2.1-or-later), with `looks_binary_path` checks and `read_blob_capped` pre-decompression size caps for loose and non-delta pack blobs.
- HEAD reflog parsing (bounded `read_regular_file_nofollow`) for the undo picker and commit message loading for amend and reword.

Subprocess `git` (via `std.sys.Command` with explicit args and no shell) handles mutating commands (`add`, `restore`, `commit`, `checkout`, `branch -D`, `merge`, `rebase`, `revert`, `cherry-pick`, `reset`, `stash`, `fetch`, `pull`, `push`, and `git apply`), `git hook run prepare-commit-msg`, the full-screen `ctrl+l` `git log --graph` viewer, and `W`-marked `git diff A...B` comparisons. Non-UTF-8 paths use a `0600` `--pathspec-from-file --pathspec-file-nul` temp file inside `git_dir`; raw untracked deletion uses `unlink_repo_file_nofollow` (`DirFd.open_dir_at_nofollow_bytes`, `open_at_bytes`, `unlink_at_bytes`).

## Custom `pkg/tui` host loop

`tui.run` accepts callbacks whose types cannot carry Blood `needs { ... }` effect annotations. `src/tui_host.blood` drives `tui.Runtime<AppMsg>` directly (`rt.poll_host`, `rt.step_bytes`, `rt.render`, `rt.flush`) so handlers can invoke `needs` effects (`lib.ReadSys`, `lib.StatSys`, `std.sys.Fs`, `std.sys.Process`, `std.sys.Clock`, `std.tasks.Tasks`), emit OSC 52 clipboard sequences, handle bracketed paste spans before `rt.rx` is compacted, suspend cleanly for terminal editors and login CLIs, and redraw immediately on `WAIT_RESIZE`, `WAIT_RESUMED`, or `WAIT_WAKE`.

When launching an interactive terminal editor or CLI login command, `src/tui_host.blood` closes `terminal.Host` (restoring cooked termios and disabling alt screen, mouse, and Kitty keyboard modes), spawns the child with `own_group: false` so it stays in the foreground process group and receives terminal input without `SIGTTIN`, then reopens `terminal.Host` and resizes `tui.Runtime` on return.

### Background worker

`src/background.blood` defines `BgJob`, `BgResult`, and `bg_worker_loop`. `run_tui` creates two unbounded `std.sync.Channel`s (`BgJob` to worker, `BgResult` to UI), starts the worker with `fork`, and keeps both channels alive for the loop. UI-thread handlers queue jobs; the loop drains `pending_jobs` via `std.mem.replace`, sends them with `try_send`, marks `dirty = true`, and preserves specific `busy_label` strings; the worker runs `run_bg_job_blocking` and calls `WakeChannel.waker().wake()` after posting each result. Results carry `repo_gen` (dropping stale results after `ctrl+r` repository switches) and `expected_gen` (preventing `BG_AI` and `BG_PREPARE_COMMIT_MSG` from overwriting user edits). The loop drains results each iteration and applies them on the UI thread (`finish_bg_job`). Idle wakeups stay at zero because `poll_host` blocks on input and the wake pipe (only the Status donut ticks while visible, continuing smoothly even during background jobs). `auto_fetch_ms = 0` is the default, so no periodic fetch timer runs unless configured.

### Host CLIs for auth

`src/auth.blood` delegates credentials to `gh` (GitHub) and `cafe` (git.cafe), mirroring T3 Code's split between API credentials and Git transport credentials. Tokens never enter `.git/config` or command logs. The token fallback sends the secret over stdin to `gh auth login --with-token` or `git credential approve`. PR status is a lazy one-shot job started when Branches becomes visible. See [docs/AUTH.md](AUTH.md).

## Platform portability and build pipeline (`build.sh`)

On Linux `x86_64`:

1. `blood build bliggity.main --emit ir` emits LLVM IR shards.
2. `build.sh` strips `@llvm.global_ctors` (matching `maria-rcks/bit/build.sh`) to skip crash-reporter setup on `--version` and startup, blanks `.blood_blame` diagnostic string payloads, folds `@__blood_blame` to `ret void`, and removes `call void @__blood_blame(...)` sites while keeping runtime trap/abort checks intact.
3. Shards compile in parallel with `clang -c -Os -fno-pic -ffunction-sections -fdata-sections -flto=full -mllvm -mergefunc-use-aliases`.
4. `build.sh` links directly with `ld.lld` (against `/usr/lib/x86_64-linux-musl` or Zig's cached musl CRT/`libc.a`) using `--lto-O2 -O2 --build-id=none --gc-sections --icf=all -s -z now -z norelro -z noseparate-code -z noexecstack -mllvm -enable-machine-outliner=always -mllvm -enable-merge-functions`, and removes `.eh_frame`, `.eh_frame_hdr`, and `.comment` via `objcopy`. If Zig's `ld.lld` arguments cannot be parsed, it warns on stderr and falls back to `clang -r` + `zig cc`.
5. On Linux `x86_64` with Blood `0.0.25`, the `0.3.1` static musl binary is `2,046,672 B` (`1.95 MiB`) with 0 dynamic libraries (`2,039,680 B` on `0.3.0`/Blood `0.0.22`, `-395,336 B` / `-16.2%` vs `0.2.0`'s `2,442,008 B`). In Blood `0.0.25`, compact 8-byte trap-site records live in `.blood_blame` (referenced by live trap helpers) rather than `.rodata`.

On macOS (`Darwin`):

- `build.sh` delegates directly to `blood build bliggity.main -o "$out"`, producing a dynamic binary linked against macOS system libraries.
- Executable path resolution uses target-gated `DarwinExeSys` (`@target(os: "macos")` calling `_NSGetExecutablePath`) in `src/app.blood` instead of `/proc/self/exe`, prepending `lib.cwd()` if the returned path is relative. Cross-target IR emission (`blood build bliggity.main --emit ir --target aarch64-apple-darwin`) confirms it lowers to `declare i32 @_NSGetExecutablePath(ptr, ptr)` with a stack `i32` length pointer and leaves Linux IR untouched.
- Browser launching in `src/auth.blood` uses `open <url>` when `std.os.target() is .MacOs` (safe because `is_valid_pr_url` requires `https://`).
- File-descriptor flags (`O_NOFOLLOW`, `O_DIRECTORY`) use Blood's target-aware `std.os.o_nofollow()`, `std.os.o_directory()`, and `lib.no_follow()`. Note that `vendor/bit/lib/repo.blood` expects Command Line Tools and bails out (`fail Pass {}`) when `/var/db/xcode_select_link` points to full `Xcode.app`.
- `scripts/install.sh` avoids GNU `install -D` and falls back to `shasum -a 256`; `scripts/verify.sh` inspects linkage with `otool -L` and file size with `stat -f%z`.
- These macOS paths are theoretically sound but **untested**: the maintainer does not own a Mac and has no way to test macOS builds.

## Known architectural limits

- `MAX_PREVIEW_BLOB_BYTES` (`512 KiB`) and binary extension filtering keep previews small. Disk and untracked files are checked with `lstat` before reading. Loose and non-delta pack Git blobs are size-checked before full decompression via `read_blob_capped` (delta pack chains still follow `bit`'s `MOST = 256 MiB` limit).
- Recent repositories persist atomically under `$XDG_STATE_HOME/bliggity/recent` (with `~/.bliggity_recent` fallback). `conflict_undo` is capped at 8 entries / `8 MiB`.
- `vendor/bit/lib/objects.blood` allocates internal pack-delta caches lazily (`SHELF = 16 MiB`) inside `lib.Store`. `bliggity` closes `lib.Store` after each snapshot or preview.
- `apply_patch_bytes` and raw-path helpers write exclusive `O_CREAT|O_EXCL` `0600` temp files inside `git_dir` (compatible with linked worktrees and submodules).
- `bit`'s `compare_disk` refuses non-UTF-8 index paths, so repositories with such paths report a partial worktree diff while mutation operations still use the raw bytes in `FileStatus.raw_path`.
- The background worker is a single thread; queued jobs run in FIFO order. Quitting waits for the active job's child process to finish.
