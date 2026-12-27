# Features

Panel-by-panel status of `bliggity 0.3.0`, marking what works, what is partial, and what is still missing compared to upstream `ziggity`, `lazygit`, and `gitui`.

## Status panel (`1`)

Shows the repository name, branch, ahead and behind counts, repository state badge (`MERGING`, `REBASING`, `CHERRY-PICK`, `REVERTING`, or `BISECTING`), staged, unstaged, and untracked counts, and the rotating ASCII torus at about 15 FPS only while visible.

## Files panel (`2`)

Loads status in-process via `maria-rcks/bit` (`compare_index`, `compare_disk`, and `find_renames`), scans untracked files while honoring nested `.gitignore`, `.git/info/exclude`, `core.excludesFile`, `!negation`, and `**` globs (displaying a `+` truncation indicator when hitting the 500-file cap), detects conflicted index stages keyed by raw path bytes, and provides filter tabs (`all`, `staged`, `unstaged`, `tracked`, `untracked`, and `conflicted`).

Supports live `/` UTF-8 filtering (substring and fuzzy) with cursor editing, flat or indented tree display (`` ` ``) with clickable directory collapse, viewport scrolling, stage/unstage toggle (`space`), stage all (`a`), discard with confirmation (`d`, warning of permanent deletion on untracked files), commit (`c`), commit without hooks (`w`), amend (`A`) with full message and body prefill, and a commit dialog with summary and body column counts, `prepare-commit-msg` hook execution, Unicode typing, and bracketed paste. Raw non-UTF-8 paths stay intact and pass to `git add`, `git restore`, conflict checkout, and untracked deletion via `--pathspec-from-file --pathspec-file-nul` or raw unlink. The hunk and line staging view (`enter`) handles untracked, CRLF, non-UTF-8 bytes, missing-final-newline, and linked-worktree patches with an optional split Unstaged | Staged layout (`staging_split = off | on | auto`, toggled for the current file with `\`).

Conflicted files open a per-block conflict resolver (`enter`, with `o`, `t`, `b`, `B`, `u`, `j`/`k`) and a whole-file conflict menu (`space`: ours, theirs, mark resolved). Resolving the last block stages the file automatically.

Missing: keyboard-driven directory collapse, range select (`v`) and bulk file actions, `.gitignore` shortcuts (`i`), and untracked scanning beyond the 500-file cap.

## Branches panel (`3`)

Loads local branches, remotes, and tags tabs (`3`, `[`, and `]`) in-process via `maria-rcks/bit`. Applies `branch_sort` on load and refresh. Displays upstream tracking, `[gone]` status, ahead and behind arrows, and `PrState`-colored PR badges (`#N:STATE`) loaded lazily in the background when the panel opens.

Local actions: checkout (`space`), create (`n`), force delete with confirmation (`d`), merge (`M`), rebase onto (`r`), sort toggle (`s`), mark ref (`W`) for `git diff <marked>...<selected>`, open PR or forge compare page (`o` or `G`), and conflict/operation menu (`m`).

Remotes actions: fetch selected remote with prune policy (`f` or `space`), edit fetch URL (`e`), remove with confirmation (`x` or `d`), and add remote with name/URL form (`a`).

Tags actions: create lightweight tag with editable target (`n`), checkout tag (`space`), delete with confirmation (`d`), and push tag to the default remote (`P`).

Missing: remote branch auto-tracking checkout, branch rename (`R`), set/unset upstream (`u`), worktree create/switch/remove, remote push-URL editing, annotated tag prompts, and `/` filtering on branch and tag lists.

## Commits panel (`4`)

Walks commits in-process via `maria-rcks/bit`, honoring `config.log_order` (`.Date`, `.AuthorDate`, and Kahn `.Topo`). Draws inline DAG lanes with per-lane glyph colors, a hollow `○` HEAD marker, dead-lane collapsing and coalescing, author colors, author initials, and merge-base-aware unpushed commit highlighting. Supports commit diff preview, reset menu (`g` for soft, mixed, or confirmed hard), revert (`t`), cherry-pick (`c`), tag at commit (`T`), detached checkout (`space`), non-blocking full-screen `git log --graph` viewer (`ctrl+l`, `a` to toggle all, `@` for top, honoring `commit_graph_scope`), and an undo picker (`ctrl+z` opens the HEAD reflog; `ctrl+y` redoes the last undo).

Interactive rebase plan (`i`) executes end to end on linear first-parent ranges (refusing ranges containing merge commits). Assign `pick`, `reword`, `edit`, `squash`, `fixup`, or `drop` with `p`, `r`, `e`, `s`, `f`, and `d`. Press `r` to open the multiline reword editor, reorder with `ctrl+j`/`ctrl+k`, and press `enter` to run `git rebase -i` with hidden pure-Blood sequence and commit editor helpers. Executable path lookup uses `/proc/self/exe` on Linux and target-gated `_NSGetExecutablePath` on macOS (untested; the maintainer does not own a Mac). Paused rebases expose the operation menu (`m`) for continue, skip, and abort.

Missing: commit range select (`v`), copy/paste commits, autosquash shortcuts, commit metadata editing, bisect good/bad/skip navigation, GPG/SSH signature verification, commit search/filter, and history pagination beyond 120 commits.

## Stash panel (`5`)

Reads the stash list in-process from `<common>/logs/refs/stash`. Supports diff preview, stash menu (`s` for tracked, include untracked, or keep index), apply (`space`), pop (`g`), and drop with confirmation (`d`).

Missing: stash rename (`r`), saving a stash as a patch file (`w`), and single-file stash.

## Diff and global views

Computes `xdiff` previews in-process via `maria-rcks/bit` with binary extension filtering and pre-decompression `read_blob_capped` / `lstat`-based `512 KiB` caps. Supports hunk jumping (`J` and `K`), maximized diff (`z`), side-by-side aligned diff (`|`) with word-level highlights (`word_add_bg` and `word_del_bg`), soft-wrap (`ctrl+w`), mouse click-to-focus and row selection, click into split staging panes, and drag-to-copy (soft-wrap and wide-glyph aware) over unified diff, side-by-side, and staging panes via OSC 52 (capped at `74,994 B` with `$TMUX`/`$STY` passthrough).

Fetch (`f`), pull (`p`), smart push (`P`, offering `--force-with-lease` on diverged/stale rejections and `-u` when no upstream is set), stage all (`git add -A`), checkout, branch create/delete, remote/tag mutations, stash ops, merge, rebase, cherry-pick, revert, reset, commit, `prepare-commit-msg`, `W` branch diffs, `ctrl+l` graph loading, custom commands, AI drafts, PR queries, and auth commands run on the background worker thread and wake the UI through `WakeChannel`. In-flight results are tagged with `repo_gen` and `expected_gen` so repository switches and user commit edits are never clobbered. Quitting while a job runs waits for the child to finish. Manual refresh (`R`) reloads the repository and re-requests PR badges.

Interactive terminal editors (`e`) and CLI login commands (`L`) close `terminal.Host` (restoring cooked termios and disabling alt screen, mouse, and Kitty keyboard modes), run with `own_group: false`, and reopen `terminal.Host` on return.

Merge, rebase, cherry-pick, revert, and bisect actions live in the operation menu (`m`) on any panel. Continue refuses while conflicts remain unstaged.

Mouse clicks focus panels, select rows, collapse or expand directories in the Files tree, and place the staging cursor; dragging copies selected text via OSC 52. Bracketed paste and UTF-8 editing work in every modal and filter. Dynamic labels and modal text render sanitized inside responsive `fit_modal_size` overlays. The command log (`@`, with output previews and `enter` output viewer) and dynamic, filterable help overlay (`?`, reflecting `key.<action>` remaps and `command.<key>` bindings) are available everywhere. Recent repositories persist atomically under `$XDG_STATE_HOME/bliggity/recent` (falling back to `~/.bliggity_recent`).

Missing: mouse drag selection inside modals, range selection (`v`) in the staging view, in-TUI credential askpass prompts, filesystem-watch auto-refresh, PR description AI generation, and custom diff renderers.

## Authentication and PR badges (`L`)

`L` detects a GitHub (`github.com`, `*.ghe.com`) or git.cafe (`git.cafe`, `*.git.cafe`) remote and opens the login menu:

- GitHub: `gh auth login --hostname <host> --git-protocol https --web` followed by `gh auth setup-git --hostname <host>`.
- git.cafe: `cafe auth login` followed by `cafe auth http setup`.
- Masked personal access token piped to `gh auth login --with-token` on GitHub when `gh` is installed, otherwise stored via `git credential approve` on stdin.
- Login status output via `gh auth status` or `cafe auth status --json`.

PR badges load once in the background when Branches opens: `gh pr list` for GitHub (filtering fork PRs) and `cafe api /repos/{owner}/{repo}/pulls` for git.cafe, parsed in pure Blood with `maria-rcks/bh`. Press `3`, click Branches, or press `R` to trigger the lazy fetch. Press `o` or `G` to open the branch's PR or compare page via `xdg-open` (Linux), `open` (macOS, untested), or `termux-open-url` (Termux).

Missing: in-UI OAuth device flow without host CLIs, HTTPS askpass prompts on auth failure, Git credential helper setup when neither `gh` nor `cafe` is installed, and PR status for forks or self-hosted GitCafe instances outside `.git.cafe`.

## Platform support

- **Linux `x86_64`**: primary tested platform. Prebuilt static musl packages ship for Arch, Debian/Ubuntu, RPM, and portable `.tar.gz`.
- **macOS (arm64)**: theoretically supported when built from source via `./build.sh` (`blood build`), with target-gated `_NSGetExecutablePath` (LLVM IR verified), `open`, target-aware `std.os` flags, and BSD-safe `scripts/install.sh` and `scripts/verify.sh`. Expects Command Line Tools (`vendor/bit/lib/repo.blood` bails out if `/var/db/xcode_select_link` points to full `Xcode.app`). No prebuilt macOS binaries ship because the maintainer does not own a Mac and has no way to test macOS builds.
- **Windows**: not supported or packaged yet.
