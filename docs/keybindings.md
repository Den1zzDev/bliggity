# Keybindings

Every active binding in `bliggity 0.3.1` across keyboard, modals, and mouse events. Press `?` inside the app for the dynamic, scrollable, filterable overlay (which reflects `key.<action>` remaps and `command.<key>` custom commands).

## Global

| Key | Action |
| --- | --- |
| `1` | Focus Status panel (rotating ASCII donut) |
| `2` | Focus Files panel (press again to cycle file filter) |
| `3` | Focus Branches panel (press again to cycle Local, Remotes, and Tags; triggers lazy PR badge fetch) |
| `4` | Focus Commits panel |
| `5` | Focus Stash panel |
| `j` / `k` / down / up arrows | Move selection or scroll |
| `h` / `l` / left / right arrows | Cycle side panels |
| `tab` | Toggle focus between side panel and Diff |
| `[` / `]` | Previous or next tab (Files filter or Branches tab) |
| `z` | Toggle maximized Diff |
| `\|` | Toggle side-by-side diff with word highlights |
| `ctrl+w` | Toggle soft-wrap rendering |
| `ctrl+l` | Open full-screen commit graph viewer (`git log --graph`) |
| `ctrl+r` | Open recent repositories switcher |
| `ctrl+z` | Open reflog undo picker (`enter` confirms with reset `--soft`) |
| `ctrl+y` | Redo the last undo |
| `f` | Fetch (on Remotes tab, fetches selected remote) |
| `p` | Pull |
| `P` | Push (offers `--force-with-lease` on diverged/stale rejection and `-u` when no upstream is set) |
| `m` | Operation menu when a merge/rebase/cherry-pick/revert/bisect is active; conflict menu on a conflicted file when clean |
| `e` | Open selected file in the configured editor (Files, staging, or Diff focus) |
| `L` | Login menu for GitHub or git.cafe (CLI login, masked token, status) |
| `y` | Yank active item (file, branch, remote URL, tag, commit, or stash) via OSC 52 |
| `@` | Open command log overlay |
| `?` | Open scrollable, filterable keybindings help overlay |
| `R` | Refresh repository in-process via `maria-rcks/bit` and reload PR badges if enabled |
| mouse wheel | Scroll active list, staging cursor, graph viewer, or open modal |
| mouse click | Focus panel, select row, collapse/expand directory, place staging cursor, or switch split staging side |
| mouse drag | Select text in Diff, side-by-side, or staging view and copy via OSC 52 on release |
| `esc` | Close modal, split, zoom, filter, or conflict resolver, or return from Diff |
| `q` / `ctrl+c` | Quit |

## Files panel (`2`)

| Key | Action |
| --- | --- |
| `space` | Stage or unstage selected file, or open conflict menu on a conflicted file |
| `a` | Stage all changes (`git add -A`) |
| `d` | Discard selected file (confirmation modal; warns on untracked files) |
| `c` | Open commit dialog (runs `prepare-commit-msg` hook when enabled) |
| `A` | Open amend dialog prefilled with full HEAD message (summary and body) |
| `w` | Open commit dialog with `--no-verify` |
| `enter` | Open line/hunk staging view, or per-block conflict resolver on a conflicted file |
| `e` | Open selected file in editor |
| `/` | Live path filter (UTF-8, cursor editing, `left`/`right`, `home`/`end`, `ctrl+u`, `ctrl+w`, bracketed paste; `enter`/`esc` exits) |
| `` ` `` | Toggle flat list and tree display |
| `m` | Operation menu when active; conflict menu if clean with a conflicted file |

## Line and hunk staging view

| Key | Action |
| --- | --- |
| `j` / `k` / down / up arrows | Move cursor |
| `J` / `K` | Jump to next or previous hunk header |
| `space` | Stage or unstage hunk or line under cursor |
| `d` | Discard hunk or line under cursor (untracked files open `ConfirmDiscard`) |
| `[` / `]` | Switch between UNSTAGED and STAGED side |
| `\` | Toggle single-pane and split Unstaged \| Staged layout for the current file |
| `c` / `A` | Commit or amend from the staging view |
| `e` | Open file in editor at the cursor line |
| `esc` / `q` | Exit staging view |

## Per-block conflict resolver

Open by pressing `enter` on a conflicted file. When the last block resolves, the file saves and stages automatically.

| Key | Action |
| --- | --- |
| `j` / `k` / down / up arrows | Next or previous conflict block |
| `o` | Keep ours for the current block |
| `t` | Keep theirs for the current block |
| `b` | Keep both (ours then theirs) |
| `B` | Keep both (theirs then ours) |
| `u` | Undo the last block resolution |
| `esc` / `q` | Leave the resolver |

## Branches panel (`3`, Local tab)

| Key | Action |
| --- | --- |
| `space` | Checkout selected branch |
| `enter` | Preview branch HEAD diff (or `git diff <marked>...<selected>` when marked) |
| `n` | New branch dialog (`git checkout -b`) |
| `d` | Delete selected branch (confirmation modal) |
| `M` | Merge selected branch into current (background job) |
| `r` | Rebase current branch onto selected (background job) |
| `s` | Toggle sort order (date or alphabetical) |
| `W` | Mark or unmark branch ref for diff comparison |
| `o` / `G` | Open selected branch's PR (or forge compare page) in the browser |

## Branches panel: Remotes tab

| Key | Action |
| --- | --- |
| `f` / `space` | Fetch selected remote (honors `fetch_prune`) |
| `e` | Edit remote fetch URL |
| `x` / `d` | Remove remote (confirmation modal) |
| `a` | Add remote (name and URL form; `tab` switches fields) |

## Branches panel: Tags tab

| Key | Action |
| --- | --- |
| `n` | New tag form (tag name and target ref; defaults to selected tag or HEAD) |
| `space` | Checkout selected tag |
| `d` | Delete tag (confirmation modal) |
| `P` | Push tag to `origin` (or first remote) |

## Commits panel (`4`)

| Key | Action |
| --- | --- |
| `enter` | Preview commit diff |
| `g` | Open reset menu (soft, mixed, or confirmed hard) |
| `t` | Revert commit (`git revert --no-edit`, background) |
| `c` | Cherry-pick commit (background) |
| `T` | Create tag at selected commit |
| `space` | Detached checkout of selected commit |
| `i` | Open interactive rebase plan editor |

## Rebase plan modal (`i`)

| Key | Action |
| --- | --- |
| `j` / `k` / arrows / wheel | Move plan cursor |
| `ctrl+j` / `ctrl+k` | Move selected commit down or up in the plan |
| `p` / `r` / `e` / `s` / `f` / `d` | Set `pick`, `reword`, `edit`, `squash`, `fixup`, or `drop` |
| `enter` | Run `git rebase -i` with the plan (background job) |
| `esc` | Cancel |

## Reword modal (`r` from plan)

| Key | Action |
| --- | --- |
| printable Unicode / bracketed paste | Edit summary or body |
| `tab` | Switch summary and body |
| `left`/`right`/`home`/`end`/`delete`/`backspace`, `ctrl+u`/`w`/`a`/`e` | Cursor editing |
| `enter` (summary) or `ctrl+enter` (body) | Save message and return to plan |
| `esc` | Cancel |

## Stash panel (`5`)

| Key | Action |
| --- | --- |
| `s` | Open stash menu (tracked, include untracked, or keep index) |
| `space` | Apply stash |
| `g` | Pop stash |
| `d` | Drop stash (confirmation modal) |

## Commit graph viewer (`ctrl+l`)

| Key | Action |
| --- | --- |
| `j` / `k` / down / up arrows | Scroll graph |
| `a` | Toggle current branch or `--all` |
| `@` | Jump to top (HEAD) |
| `esc` / `q` | Close graph viewer |

## Modals

| Modal | Keys |
| --- | --- |
| Help (`?`) | Printable UTF-8 filters with cursor editing (including `q` and `?` while filtering), `backspace`/`delete` edit, `j`/`k`/arrows/wheel scroll, `esc` clears/closes |
| Command log (`@`) | `j`/`k`/arrows/wheel scroll, `enter` opens full captured output, `esc`/`@`/`q` close |
| Command output (custom command or auth status) | `j`/`k`/arrows/wheel scroll, `enter`/`esc`/`q` close |
| Recent repositories (`ctrl+r`) | `j`/`k`/arrows/wheel move, `enter` switches (validates repo and reloads config), `esc` closes |
| Commit or Amend (`c` / `A` / `w`) | Printable Unicode and bracketed paste, `backspace`/`delete`, cursor keys, `ctrl+u`/`w`/`a`/`e`, `tab` switches summary and body, `enter` submits from summary (`ctrl+enter` submits from body; `enter` inserts newline in body), `ctrl+g` drafts focused field with `ai.command`, `esc` cancels |
| New branch (`n`) | UTF-8 typing/paste, cursor editing, `enter` creates branch, `esc` cancels |
| Remote add/edit (`a` / `e`) | UTF-8 typing/paste, `tab` switches fields on Add Remote, `enter` submits, `esc` cancels |
| New tag (`n` in Tags/Commits) | Tag name and target ref, `tab` switches fields, `enter` creates, `esc` cancels |
| Confirm modals (`d`, remove remote, reset hard, force push, set upstream, undo, delete tag) | `y`/`Y` or `enter` confirms, `n`/`N` or `esc` cancels |
| Menus (Reset, Stash, Conflict, Operation, Auth) | `j`/`k`/arrows/wheel move, `enter` selects, `esc` cancels |
| Undo picker (`ctrl+z`) | `j`/`k`/arrows/wheel move, `enter` opens confirmation, `esc` cancels |
| Rebase plan (`i`) | See Rebase plan modal above |
| Auth token (`L` then Paste token) | Masked input, bracketed paste, cursor editing, `enter` submits, `esc` cancels (clears buffer) |

## Config remaps and custom commands

`key.<action>` remaps `quit`, `refresh`, `file_filter`, `toggle_fullscreen`, `conflict_menu`, `login`, `fetch`, `pull`, `push`, `command_log`, and `editor`. `command.<key>` binds a key spec to a shell command; custom commands take precedence over built-ins and open the output viewer when finished.

Key specs accept a single character (case-sensitive) or `space`, `enter`/`return`, `tab`, `backtab`, `esc`/`escape`, `backspace`, `insert`, `delete`/`del`, `up`, `down`, `left`, `right`, `home`, `end`, `pageup`/`pgup`, `pagedown`/`pgdn`, and `f1` through `f12`, with optional `ctrl+` (`c-`), `alt+` (`a-`), or `shift+` (`s-`) prefixes. `shift+` / `s-` is enforced against `MOD_SHIFT`, and `ctrl+` / `alt+` letter matching is case-insensitive.
