# Configuration

`bliggity` loads defaults, then applies these files in order, each overriding the previous:

1. `BLIGGITY_CONFIG` (or `ZIGGITY_CONFIG` when `BLIGGITY_CONFIG` is unset)
2. `<git_dir>/ziggity.ini`
3. `<git_dir>/bliggity.ini`

Full-line and unquoted inline comments starting with `#` or `;` are stripped. Unknown keys and invalid color names emit startup warnings. Duplicate `command.<key>` bindings across config layers override earlier entries instead of stacking. Like upstream `ziggity`, `bliggity` never reads `.ziggity.ini` or `.bliggity.ini` from a working tree and warns at startup if either exists so you can move it into `.git/`.

Because `command.<key>`, `editor_command`, and `ai.command` execute shell commands, keep these config files restricted to trusted local locations.

## Example `.git/bliggity.ini`

```ini
# Sorting and graph display
file_sort = name             # name | status
branch_sort = date           # date | alphabetical | name
log_order = date             # date | topo | author_date
commit_graph = on            # off | focused | on
commit_graph_scope = current # current | all
fetch_prune = git            # git | on | off

# Commit editor guides and hooks
commit_summary_limit = 50
commit_body_guide = 72
prepare_commit_msg_hook = true

# Initial view toggles
soft_wrap = false            # alias: wrap_diff
show_file_tree = false
staging_split = auto         # off | on | auto (split when a file has both sides)

# Editor resolution: editor_command, editor_preset, then GIT_EDITOR/$VISUAL/$EDITOR, then vim
editor_command =
editor_preset =
editor_in_terminal =         # empty = preset default; true | false overrides

# Off by default to keep zero idle work.
# Set auto_fetch_ms (or fetch_interval_secs) to enable periodic background fetches.
auto_fetch_ms = 0
# fetch_interval_secs = 60

# Pull request badges (lazy one-shot load when Branches opens; no startup network)
pr_status = true

# Optional AI commit message drafting via a stdin -> stdout command
# ai.command = pi -p
ai.command =
ai.commit.auto_title = false
ai.commit.auto_description = false
ai.commit.style_defaults = true
ai.commit.instructions =

# 256-color palette indices (0 to 255)
color.selected_bg = 24
color.inactive_selected_bg = 8
color.selected_fg = 15
color.active = 2
color.inactive_border = 8
color.muted = 8
color.title = 7
color.accent = 14
color.staged = 2
color.unstaged = 9
color.warning = 11
color.added = 2
color.removed = 9
color.word_add_bg = 22
color.word_del_bg = 52
color.hunk = 14
color.header = 13
color.hash = 3
color.tag = 3
color.footer = 12
color.footer_key = 14

# Key remaps and custom commands
key.quit = q
key.refresh = R
key.file_filter = /
key.toggle_fullscreen = z
key.conflict_menu = m
key.login = L
key.fetch = f
key.pull = p
key.push = P
key.command_log = @
key.editor = e

command.E = git commit --amend --no-edit
command.ctrl+t = git status --short
```

## Applied settings

- **`log_order`**: `date` (default), `author_date`, or `topo` (Kahn topological sort). Honored both by the in-process commit walk and by `ctrl+l` (`git log --graph`).
- **`staging_split`**: `off` (single pane), `on` (always split when a file has changes), or `auto` (default: split only when a file has both staged and unstaged changes). Accepted truthy aliases for `on` are `true`, `1`, and `split`. Toggle the current file with `\`.
- **`branch_sort`**: `date` (default) or `alphabetical` (alias `name`).
- **`soft_wrap`** (alias **`wrap_diff`**): initial diff wrapping state.
- **`editor_command`, `editor_preset`, `editor_in_terminal`**: `e` opens the selected file. `editor_command` substitutes `{{filename}}` (shell-quoted) and `{{line}}`, appending the filename if `{{filename}}` is omitted. Terminal presets (`vi`, `vim`, `nvim`, `lvim`, `nano`, `emacs`, `micro`, `helix`/`hx`, `kakoune`/`kak`) suspend the TUI and close `terminal.Host`; GUI presets (`vscode`/`code`/`code-insiders`, `sublime`/`subl`, `zed`, `bbedit`, `xcode`, `xed`) launch detached. Auto-detection checks `GIT_EDITOR`, `VISUAL`, `EDITOR`, and falls back to `vim`.
- **`prepare_commit_msg_hook`**: default `true`. Opening the commit dialog runs the repository's `prepare-commit-msg` hook via `git hook run` and prefills the dialog from its output.
- **`auto_fetch_ms` / `fetch_interval_secs`**: default `0` (disabled). When nonzero, the host loop schedules periodic background `git fetch` jobs. Idle CPU remains zero when disabled.
- **`commit_graph_scope`**: initial scope of the `ctrl+l` graph viewer (`current` or `all`).
- **`pr_status`**: default `true`. Lazily fetches PR badges once when Branches first opens via `gh` (GitHub) or `cafe` (git.cafe). Skipped silently when no supported forge remote or CLI exists.
- **`ai.command`** (alias **`ai_command`**): optional shell filter reading a prompt on stdin and writing completion text on stdout. `ctrl+g` in the commit dialog drafts the focused field (with `expected_gen` protection so typed edits are never overwritten); **`ai.commit.auto_title`** (alias `auto_generate_commit_title`) and **`ai.commit.auto_description`** (alias `auto_generate_commit_description`) share a single staged diff snapshot when the dialog opens. Prompts include up to 8 recent commit subjects and mark diffs truncated past `65 KiB`. **`ai.commit.style_defaults`** (alias `ai_commit_style_defaults`) toggles style guidance. **`ai.commit.instructions`** loads a Markdown file (absolute or relative safe path inside `<git_dir>`, capped at `64 KiB` with `O_NOFOLLOW`).
- **`color.<name>`**: 256-color palette indices (`0` to `255`). Invalid names or out-of-range values emit startup warnings.
- **`key.<action>`**: remaps `quit`, `refresh`, `file_filter`, `toggle_fullscreen`, `conflict_menu`, `login`, `fetch`, `pull`, `push`, `command_log`, and `editor`. See [docs/keybindings.md](keybindings.md) for key-spec syntax and aliases.
- **`command.<key>`**: runs a shell command in the repository root and displays its output in the output viewer. Custom commands take precedence over built-in bindings.
- **Credential storage**: `bliggity` never writes tokens to configuration or repository files. GitHub login delegates to `gh`, git.cafe login delegates to `cafe`, and the token fallback pipes the secret to `gh auth login --with-token` or `git credential approve` on stdin.
