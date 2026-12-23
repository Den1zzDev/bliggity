# Keybindings

Every active binding in `bliggity 0.1.0` across keyboard, modals, and mouse wheel events. Press `?` inside the app for the scrollable, filterable overlay.

## Global

| Key | Action |
| --- | --- |
| `1` | Focus Status panel (shows the rotating ASCII donut) |
| `2` | Focus Files panel (press again to cycle the file filter) |
| `3` | Focus Branches panel (press again to cycle Local, Remotes, and Tags) |
| `4` | Focus Commits panel |
| `5` | Focus Stash panel |
| `j` / `k` / down / up arrows | Move selection or scroll |
| `h` / `l` / left / right arrows | Cycle side panels |
| `tab` | Toggle focus between the side panel and Diff |
| `[` / `]` | Previous or next tab (Files filter or Branches tab) |
| `z` | Toggle maximized Diff |
| `\|` | Toggle side-by-side diff view with word highlights |
| `ctrl+w` | Toggle soft-wrap rendering |
| `ctrl+l` | Open full-screen commit graph viewer (`git log --graph`) |
| `ctrl+r` | Open recent repositories switcher |
| `ctrl+z` | Undo last HEAD move (`git reset --soft HEAD@{1}`) |
| `f` | Fetch |
| `p` | Pull |
| `P` | Push (offers `--force-with-lease` on rejection) |
| `y` | Yank the active item (file, branch, remote URL, tag, commit, or stash) via OSC 52 |
| `@` | Open command log overlay |
| `?` | Open scrollable, filterable keybindings help overlay |
| `R` | Refresh repository in-process via `maria-rcks/bit` |
| mouse wheel | Scroll the active list, staging cursor, graph viewer, or open modal |
| `esc` | Close modal, split, zoom, filter, or return from Diff |
| `q` / `ctrl+c` | Quit |

## Files panel (`2`)

| Key | Action |
| --- | --- |
| `space` | Stage or unstage the selected file |
| `a` | Stage all changes (`git add -A`) |
| `d` | Discard the selected file (confirmation modal; warns on untracked files) |
| `c` | Open commit message dialog |
| `A` | Open amend commit dialog |
| `enter` | Open line and hunk staging view |
| `/` | Live path filter (substring and fuzzy; `backspace` edits, `enter` or `esc` exits) |
| `` ` `` | Toggle flat list and tree display |
| `m` | Open conflict menu (on conflicted files) |

## Line and hunk staging view

| Key | Action |
| --- | --- |
| `j` / `k` / down / up arrows | Move cursor |
| `J` / `K` | Jump to next or previous hunk header |
| `space` | Stage or unstage hunk or line under cursor |
| `d` | Discard hunk or line under cursor (untracked files open `ConfirmDiscard`) |
| `[` / `]` / `\` | Switch unstaged and staged side |
| `esc` / `q` | Exit staging view |

## Branches panel (`3`, Local tab)

| Key | Action |
| --- | --- |
| `space` | Checkout selected branch |
| `enter` | Preview branch HEAD diff (or `git diff <marked>...<selected>` when marked) |
| `n` | New branch dialog (`git checkout -b`) |
| `d` | Delete selected branch (confirmation modal) |
| `M` | Merge selected branch into current |
| `r` | Rebase current branch onto selected |
| `s` | Toggle sort order (date or alphabetical) |
| `W` | Mark or unmark branch ref for diff comparison |

## Commits panel (`4`)

| Key | Action |
| --- | --- |
| `enter` | Preview commit diff |
| `g` | Open reset menu (soft, mixed, or confirmed hard) |
| `t` | Revert commit (`git revert --no-edit`) |
| `c` | Cherry-pick commit |
| `i` | Open rebase plan preview (`p`, `r`, `e`, `s`, `f`, or `d`) |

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
| Help (`?`) | Printable ASCII filters, `backspace` edits filter, `j`, `k`, arrows, or wheel scroll, `esc`, `?`, or `q` close |
| Command log (`@`) | `j`, `k`, arrows, or wheel scroll, `esc`, `@`, or `q` close |
| Recent repositories (`ctrl+r`) | `j`, `k`, arrows, or wheel move, `enter` switches (validates repository and reloads config), `esc` closes |
| Commit or Amend (`c` / `A`) | Printable ASCII types, `backspace` deletes, `tab` switches summary and body, `enter` submits from summary (`ctrl+enter` submits from body; `enter` inserts newline in body), `esc` cancels |
| New branch (`n`) | Printable ASCII types, `backspace` deletes, `enter` creates branch, `esc` cancels |
| Confirm modals (`d`, hard reset, force push) | `y` or `enter` confirms, `n` or `esc` cancels |
| Menus (Reset, Stash, Conflict) | `j`, `k`, arrows, or wheel move, `enter` selects, `esc` cancels |
| Rebase plan preview (`i`) | `j`, `k`, arrows, or wheel move, `p`, `r`, `e`, `s`, `f`, or `d` sets action, `enter` shows preview toast, `esc` closes |
