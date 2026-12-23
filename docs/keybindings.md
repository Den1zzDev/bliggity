# Keybindings

Only bindings wired in `bliggity 0.1.0` are listed here. Press `?` inside the app for the searchable overlay.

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
| `\|` | Toggle side-by-side diff view |
| `ctrl+w` | Toggle soft-wrap flag |
| `ctrl+l` | Open full-screen commit graph viewer |
| `ctrl+r` | Open recent repositories switcher |
| `ctrl+z` | Undo last HEAD move (`git reset --soft HEAD@{1}`) |
| `f` | Fetch |
| `p` | Pull |
| `P` | Push (offers `--force-with-lease` on rejection) |
| `y` | Yank current item to clipboard via OSC 52 |
| `@` | Open command log overlay |
| `?` | Open searchable keybindings help overlay |
| `R` | Refresh repository in-process via `maria-rcks/bit` |
| `esc` | Close modal / split / zoom / filter / return from Diff |
| `q` / `ctrl+c` | Quit |

## Files panel (`2`)

| Key | Action |
| --- | --- |
| `space` | Stage or unstage selected file |
| `a` | Stage all changes (`git add -A`) |
| `d` | Discard selected file (confirmation modal) |
| `c` | Open commit message dialog |
| `A` | Open amend commit dialog |
| `enter` | Open line/hunk staging view |
| `/` | Live path filter (substring + fuzzy) |
| `` ` `` | Toggle flat list / collapsible tree view |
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
| `enter` | Preview branch HEAD commit diff |
| `n` | New branch dialog (`git checkout -b`) |
| `d` | Delete selected branch (confirmation modal) |
| `M` | Merge selected branch into current |
| `r` | Rebase current branch onto selected |
| `s` | Toggle sort order (date / alphabetical) |
| `W` | Mark / unmark branch ref |

## Commits panel (`4`)

| Key | Action |
| --- | --- |
| `enter` | Preview commit diff |
| `g` | Open reset menu (soft / mixed / hard) |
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
