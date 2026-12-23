# Third-party licenses

`bliggity` is distributed under GPL-2.0-only (see [LICENSE](LICENSE)) because it incorporates code from `maria-rcks/bit`. Each vendored or adapted component keeps its original license.

## `maria-rcks/bit` (GPL-2.0-only and transitive notices)

- Repository is <https://github.com/maria-rcks/bit>.
- Commit is `5ab98c4a4b3e4627a1c8e95f6e2dd606a135ba73`.
- Vendored path is `vendor/bit/lib/` (40 Blood source files; `front.blood`, `refresh.blood`, and `worktree_write.blood` are omitted as unused CLI and write modules).
- License and notice files:
  - `vendor/bit/LICENSE` (GPL-2.0-only)
  - `vendor/bit/THIRD-PARTY.md` (upstream third-party attribution summary)
  - `vendor/bit/licenses/lgpl-2.1.txt` (LGPL-2.1-or-later, covering `vendor/bit/lib/xdiff.blood`, ported from git's `xdiff`)
  - `vendor/bit/licenses/blood-MIT.txt` (Blood packages MIT notice)
  - `vendor/bit/licenses/musl-MIT.txt` (musl libc MIT notice, linked statically)
  - `vendor/bit/licenses/unicode.txt` (Unicode license)

`maria-rcks/bit` provides the in-process Git engine for repository discovery, object store, packed and loose refs, index parsing, working-tree and index comparisons, rename detection, commit history, ahead and behind counting, and `xdiff` line diffing.

## `maria-rcks/bh` (MIT)

- Repository is <https://github.com/maria-rcks/bh>.
- Commit is `97b69b83da1951d8c8120103da6900268db48de2`.
- Vendored path is `vendor/bh/json.blood`.
- License copy is `vendor/bh/LICENSE`.

`maria-rcks/bh` provides the pure-Blood JSON parser (`bh.parse_json`) for reading pull request status output from `bh` or `gh`.

## `simoarpe/ziggity` (MIT)

- Repository is <https://github.com/simoarpe/ziggity>.
- Commit is `e0d7f269afa0fd2df6a10750a8b71ba21502bded`.
- Copyright (c) 2026 Simone Arpe.
- License copy is `vendor/ziggity/LICENSE` (full MIT license text).

`bliggity` is an unofficial fork and rewrite inspired by `ziggity`'s 5-panel layout, keybindings, 256-color theme defaults, author palette, rotating ASCII torus math (`src/donut.blood`, adapted from `src/donut.zig`), and benchmark script (`docs/bench/`).

## Blood compiler and packages

`bliggity` targets Blood `0.0.20` and declares 3 direct first-party packages in `package.blood` (locked in `package.lock`):

- `tui` (`pkg/tui`, with transitive `terminal`, `ansi`, `fuzzy`, `ui.doc`, and `ui.tokens`)
- `git` (`pkg/git`, with transitive `diff` and `walk`)
- `regex` (`pkg/regex`)

This summary is not legal advice. Check the license files under `vendor/` and your installed Blood toolchain before redistributing builds.
