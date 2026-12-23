# Features

Panel-by-panel status of `bliggity 0.1.0`, marking what works, what is partial, and what is missing compared to upstream `ziggity`.

## Status panel (`1`)

Works today. Shows the repository name, branch, ahead and behind counts, repository state badge (`MERGING`, `REBASING`, `CHERRY-PICK`, `REVERTING`, or `BISECTING`), staged, unstaged, and untracked counts, and the rotating ASCII torus about splash at about 15 FPS only while visible.

## Files panel (`2`)

Works today. Loads status in-process via `maria-rcks/bit` (`compare_index`, `compare_disk`, and `find_renames`), scans untracked files while skipping simple `.gitignore` matches, detects conflicted index stages, and provides filter tabs (`all`, `staged`, `unstaged`, `tracked`, `untracked`, and `conflicted`). Supports live `/` substring and fuzzy filtering, flat or indented tree display (`` ` ``) with viewport scrolling, stage and unstage toggle (`space`), stage all (`a`), discard with confirmation (`d`, warning of permanent deletion on untracked files), commit (`c`) and amend (`A`) dialogs with summary and body column counts, an error-checked conflict menu (`m` with take ours, take theirs, and mark resolved), and a hunk and line staging view (`enter`) that handles untracked, CRLF, non-UTF-8, missing-final-newline, and linked-worktree patches. Staging-view discard on untracked files routes through the permanent-delete confirmation modal.

Missing. Interactive directory collapse in tree view, range select (`v`), external editor launch (`e`), split unstaged and staged dual-pane view, discard all (`D`), ignore-file shortcut (`i`), and no-verify commit (`w`).

## Branches panel (`3`)

Works today. Loads local branches, remotes, and tags tabs (`3`, `[`, and `]`) in-process via `maria-rcks/bit`. Applies `branch_sort` on load and refresh. Shows upstream tracking, `[gone]` status, and ahead and behind arrows. Supports checkout (`space`), branch creation (`n`), force delete with confirmation (`d`), merge (`M`), rebase onto (`r`), sort toggle (`s` between date and name), annotated-tag commit diff peeling, and `W` mark ref (shows `[mark:<ref>]` and runs `git diff <marked>...<selected>`).

Partial. Pull request badge rendering (`#N:STATE`) and the `bh.parse_json` decoder (`parse_pr_list_json` and `find_pr_for_branch`) are unit-tested. `load_pr_statuses` is not called on startup yet.

Missing. Remote branch auto-tracking checkout, rename (`R`), set upstream (`u`), worktree creation (`w`), and remote add, edit, or remove.

## Commits panel (`4`)

Works today. Walks commits in-process via `maria-rcks/bit`. Draws inline DAG lanes with a hollow `○` HEAD marker, dead-lane collapsing and coalescing, author colors, author initials, and unpushed commit highlighting. Supports commit diff preview, reset menu (`g` for soft, mixed, or confirmed hard), revert (`t`), cherry-pick (`c`), full-screen `git log --graph` viewer (`ctrl+l`, `a` to toggle all, `@` for top), and undo (`ctrl+z` via `git reset --soft HEAD@{1}`).

Partial. The rebase plan modal (`i`) lets you assign `pick`, `reword`, `edit`, `squash`, `fixup`, or `drop` to commits, but pressing `enter` only displays a preview toast and does not run `git rebase -i`.

Missing. Reordering commits (`ctrl+j` and `ctrl+k`), autosquash, commit metadata editing, range select (`v`), tagging (`T`), bisect, and signature verification (`x`).

## Stash panel (`5`)

Works today. Reads the stash list in-process from `<common>/logs/refs/stash`. Supports diff preview, stash menu (`s` for tracked, include untracked, or keep index), apply (`space`), pop (`g`), and drop with confirmation (`d`).

Missing. Stash rename (`r`), saving a stash as a patch file (`w`), and single-file stash.

## Diff and global views

Works today. Computes `xdiff` previews in-process via `maria-rcks/bit` with binary extension filtering and `stat`-based `512 KiB` disk caps. Supports hunk jumping (`J` and `K`), maximized diff (`z`), side-by-side aligned diff (`|`) with word-level highlights (`word_add_bg` and `word_del_bg`), soft-wrap rendering (`ctrl+w`), fetch (`f`), pull (`p`), push (`P`, offering `--force-with-lease` on rejection), recent repository switching (`ctrl+r`, validating the target repository and reloading config), command log overlay (`@`), scrollable and filterable help overlay (`?`), tab-aware OSC 52 yank (`y`), mode-aware mouse wheel scrolling across lists, staging, graph, and all menus and modals, resize and resume redraw handling, terminal escape sanitization on all dynamic labels and modal titles and messages, and manual refresh (`R`).

Missing. Mouse click-to-focus and drag-to-copy, UTF-8 and bracketed-paste text input in modals, raw non-UTF-8 filename handling for `git` mutations, AI commit and pull request generation, HTTPS credential askpass helper, custom shell command execution, custom keybinding remaps, and background auto-fetch.
