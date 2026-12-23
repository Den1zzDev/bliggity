# Keybindings

Every active binding in `bliggity 0.1.0` (keyboard, modals, and mouse wheel). Press `?` inside the app for the scrollable, filterable overlay.

## Global

| Key | Action |
| --- | --- |
| `1` | Focus Status panel (shows spinning ASCII donut) |
| `2` | Focus Files panel (press again to cycle file filter) |
| `3` | Focus Branches panel (press again to cycle Local / Remotes / Tags) |
| `4` | Focus Commits panel |
| `5` | Focus Stash panel |
| `j` / `k` / `↓` / `↑` | Move selection or scroll |
| `h` / `l` / `←` / `→` | Cycle side panels |
| `tab` | Toggle focus between side panel and Diff |
| `[` / `]` | Previous / next tab (Files filter or Branches tab) |
| `z` | Toggle maximized Diff |
| `\|` | Toggle side-by-side diff view (with word highlights) |
| `ctrl+w` | Toggle soft-wrap rendering |
| `ctrl+l` | Open full-screen commit graph viewer (`git log --graph`) |
| `ctrl+r` | Open recent repositories switcher |
| `ctrl+z` | Undo last HEAD move (`git reset --soft HEAD@{1}`) |
| `f` | Fetch |
| `p` | Pull |
| `P` | Push (offers `--force-with-lease` on rejection) |
| `y` | Yank active item (file / branch / remote URL / tag / commit / stash) via OSC 52 |
| `@` | Open command log overlay |
| `?` | Open scrollable, filterable keybindings help overlay |
| `R` | Refresh repository in-process via `maria-rcks/bit` |
| mouse wheel | Scroll active list, staging cursor, graph viewer, or open modal |
| `esc` | Close modal / split / zoom / filter / return from Diff |
| `q` / `ctrl+c` | Quit |

## Files panel (`2`)

| Key | Action |
| --- | --- |
| `space` | Stage or unstage selected file |
| `a` | Stage all changes (`git add -A`) |
| `d` | Discard selected file (confirmation modal; warns permanent delete on untracked) |
| `c` | Open commit message dialog |
| `A` | Open amend commit dialog |
| `enter` | Open line/hunk staging view |
| `/` | Live path filter (substring + fuzzy; `backspace` edits, `enter`/`esc` exits) |
| `` ` `` | Toggle flat list / tree display |
| `m` | Open conflict resolution menu (on conflicted files) |

## Line/hunk staging view

| Key | Action |
| --- | --- |
| `j` / `k` / `↓` / `↑` | Move cursor |
| `J` / `K` | Jump to next / previous hunk header |
| `space` | Stage or unstage hunk/line under cursor |
| `d` | Discard hunk/line under cursor |
| `[` / `]` / `\` | Switch unstaged / staged side |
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
| `s` | Toggle sort order (date / alphabetical) |
| `W` | Mark / unmark branch ref for diff comparison |

## Commits panel (`4`)

| Key | Action |
| --- | --- |
| `enter` | Preview commit diff |
| `g` | Open reset menu (soft / mixed / confirmed hard) |
| `t` | Revert commit (`git revert --no-edit`) |
| `c` | Cherry-pick commit |
| `i` | Open rebase plan preview (`p`/`d`/`s`/`f`/`r`/`e`) |

## Stash panel (`5`)

| Key | Action |
| --- | --- |
| `s` | Open stash menu (tracked / untracked / keep index) |
| `space` | Apply stash |
| `g` | Pop stash |
| `d` | Drop stash (confirmation modal) |

## Commit graph viewer (`ctrl+l`)

| Key | Action |
| --- | --- |
| `j` / `k` / `↓` / `↑` | Scroll graph |
| `a` | Toggle current branch vs `--all` |
| `@` | Jump to top (HEAD) |
| `esc` / `q` | Close graph viewer |

## Modals

| Modal | Keys |
| --- | --- |
| Help (`?`) | Printable ASCII filters, `backspace` edits filter, `j`/`k`/`↓`/`↑` scroll, `esc`/`?`/`q` close |
| Command log (`@`) | `j`/`k`/`↓`/`↑` scroll, `esc`/`@`/`q` close |
| Recent repos (`ctrl+r`) | `j`/`k`/`↓`/`↑` move, `enter` switch (validates repo & reloads config), `esc` close |
| Commit / Amend (`c`/`A`) | Printable ASCII types, `backspace` deletes, `tab` switches summary/body, `enter` submits summary (`ctrl+enter` submits from body; `enter` inserts newline in body), `esc` cancels |
| New branch (`n`) | Printable ASCII types, `backspace` deletes, `enter` creates branch, `esc` cancels |
| Confirm modals (`d`, hard reset, force push) | `y`/`enter` confirms, `n`/`esc` cancels |
| Menus (Reset / Stash / Conflict) | `j`/`k`/`↓`/`↑` move, `enter` selects, `esc` cancels |
| Rebase plan preview (`i`) | `j`/`k`/`↓`/`↑` move, `p`/`r`/`e`/`s`/`f`/`d` set action, `enter` shows preview toast, `esc` closes |
