# Configuration

`bliggity` loads defaults, then applies these files in order, each overriding the previous:

1. the file at `BLIGGITY_CONFIG` (or `ZIGGITY_CONFIG` when `BLIGGITY_CONFIG` is unset)
2. `<git_dir>/ziggity.ini`
3. `<git_dir>/bliggity.ini`

Full-line and unquoted inline comments starting with `#` or `;` are stripped. Like upstream `ziggity`, `bliggity` never reads `.ziggity.ini` from a working tree. It warns at startup if one exists so you can move it into `.git/`.

## Example `.git/bliggity.ini`

```ini
# Sorting and graph display
file_sort = name            # name | status
branch_sort = date          # date | alphabetical
log_order = date            # date | topo | author_date
commit_graph = on           # off | focused | on
fetch_prune = git           # git | on | off

# Commit editor guides
commit_summary_limit = 50
commit_body_guide = 72

# Initial view toggles
soft_wrap = false
show_file_tree = false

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
```

## Parsed but not yet applied or executed

For compatibility with upstream `ziggity` configs, `src/config.blood` parses `commit_graph_scope`, `staging_split`, `editor_command`, `ai.command`, `ai.commit.auto_title`, `ai.commit.auto_description`, `ai.commit.style_defaults`, and `command.<key>`. `bliggity 0.1.0` does not apply or execute them yet.
