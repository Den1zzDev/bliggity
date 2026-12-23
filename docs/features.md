# Features

Panel-by-panel status of `bliggity 0.1.0`, noting clearly what works today and what is not yet ported from upstream `ziggity`.

## Status panel (`1`)

- **Works:** Repository name, branch, ahead/behind counts, repo state badge (`MERGING`, `REBASING`, `CHERRY-PICK`, `REVERTING`, `BISECTING`), staged/unstaged/untracked counts, and the rotating ASCII torus about splash (15 FPS only while visible).

## Files panel (`2`)

- **Works:** In-process status via `maria-rcks/bit` (`compare_index`, `compare_disk`, `find_renames`), untracked scan respecting simple `.gitignore` rules, conflict stage detection, file filter tabs (`all`, `staged`, `unstaged`, `tracked`, `untracked`, `conflicted`), live `/` filter (substring + fuzzy), collapsible tree view toggle (`` ` ``), stage/unstage toggle (`space`), stage all (`a`), discard with confirm (`d`), commit (`c`) and amend (`A`) dialogs with 50/72 guides, conflict resolution menu (`m`: take ours / take theirs / mark resolved), and hunk/line staging view (`enter`).
- **Missing:** Range select (`v`), external editor launch (`e`), split unstaged+staged dual-pane view, discard-all (`D`), ignore-file shortcut (`i`), no-verify commit (`w`).

## Branches panel (`3`)

- **Works:** Local branches, remotes, and tags tabs (`3`, `[`, `]`) loaded in-process via `maria-rcks/bit`; upstream tracking, `[gone]` status, ahead/behind arrows, checkout (`space`), create branch (`n`), force delete with confirm (`d`), merge (`M`), rebase onto (`r`), sort toggle (`s`: date/name), mark ref (`W`).
- **Partial:** PR status badge rendering (`#N:STATE`) and `bh.parse_json` decoder are built and tested, but background PR fetching at startup is not wired yet.
- **Missing:** Remote branch auto-tracking checkout, rename (`R`), set upstream (`u`), worktree creation (`w`), remote add/edit/remove.

## Commits panel (`4`)

- **Works:** In-process commit walk via `maria-rcks/bit`, inline DAG lane prefixes with hollow `○` HEAD marker and author colors, unpushed commit highlighting, author initials, commit diff preview, reset menu (`g`: soft/mixed/hard), revert (`t`), cherry-pick (`c`), full-screen `git log --graph` viewer (`ctrl+l`, `a` toggle all, `@` top), undo (`ctrl+z` via `git reset --soft HEAD@{1}`).
- **Partial:** Rebase plan modal (`i`) lets you toggle `pick`/`reword`/`edit`/`squash`/`fixup`/`drop` across commits, but pressing `enter` currently reports preview status instead of executing `git rebase -i`.
- **Missing:** Reordering commits (`ctrl+j`/`ctrl+k`), autosquash, commit metadata editing, range select (`v`), tagging (`T`), bisect, verify signature (`x`).

## Stash panel (`5`)

- **Works:** In-process stash list from `<common>/logs/refs/stash`, diff preview, stash menu (`s`: tracked / include untracked / keep index), apply (`space`), pop (`g`), drop with confirm (`d`).
- **Missing:** Stash rename (`r`), save stash as patch (`w`), single-file stash.

## Diff & global views

- **Works:** In-process `xdiff` previews via `maria-rcks/bit` (binary & `512 KiB` caps), hunk jumping (`J`/`K`), maximize diff (`z`), side-by-side aligned diff (`|`) with word-level span calculation, soft-wrap toggle (`ctrl+w`), fetch (`f`), pull (`p`), smart push (`P`, offers `--force-with-lease` on rejection), recent repos switcher (`ctrl+r`), command log overlay (`@`), searchable help overlay (`?`), OSC 52 yank (`y`), manual refresh (`R`).
- **Missing:** Mouse click-to-focus and drag-to-copy, AI commit/PR generation, HTTPS credential askpass helper, custom shell commands execution, custom keybinding remaps, background auto-fetch.
