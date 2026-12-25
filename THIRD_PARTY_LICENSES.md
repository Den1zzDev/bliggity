# Third-party licenses

`bliggity` is distributed under GPL-2.0-only (see [LICENSE](LICENSE)) because it incorporates code from `maria-rcks/bit`. Each vendored or adapted component keeps its original license.

## `maria-rcks/bit` (GPL-2.0-only and transitive notices)

- Repository is <https://github.com/maria-rcks/bit>.
- Commit is `a688328283290e2ff5feffcbcd27aa3997948c9f`.
- Vendored path is `vendor/bit/lib/` (26 `namespace lib` Blood source files; `namespace bit.*` CLI/write modules and `wlib/`-dependent modules such as `front.blood`, `ort.blood`, `refresh.blood`, `lockfile.blood`, and `worktree_write.blood` are omitted as unused).
- License and notice files:
  - `vendor/bit/LICENSE` (GPL-2.0-only)
  - `vendor/bit/THIRD-PARTY.md` (upstream third-party attribution summary)
  - `vendor/bit/licenses/lgpl-2.1.txt` (LGPL-2.1-or-later, covering `vendor/bit/lib/xdiff.blood`, ported from git's `xdiff`)
  - `vendor/bit/licenses/jgit-edl.txt` (Eclipse Distribution License 1.0, retained verbatim with upstream `vendor/bit/THIRD-PARTY.md`; covers unvendored `wlib/histogram.blood`)
  - `vendor/bit/licenses/blood-MIT.txt` (Blood packages MIT notice)
  - `vendor/bit/licenses/musl-MIT.txt` (musl libc MIT notice, linked statically)
  - `vendor/bit/licenses/unicode.txt` (Unicode license)

`maria-rcks/bit` provides the in-process Git engine for repository discovery, object store, packed and loose refs, index parsing, working-tree and index comparisons, rename detection, commit history, ahead and behind counting, and `xdiff` line diffing.

## `maria-rcks/bh` (MIT)

- Repository is <https://github.com/maria-rcks/bh>.
- Commit is `e3cfe9834e23c9dae782181a8e106f5a09ceb749`.
- Vendored path is `vendor/bh/json.blood`.
- License copy is `vendor/bh/LICENSE`.

`maria-rcks/bh` provides the pure-Blood JSON parser (`bh.parse_json`) for reading pull request status output from `gh` and `cafe`.

## `simoarpe/ziggity` (MIT)

- Repository is <https://github.com/simoarpe/ziggity>.
- Commit is `e0d7f269afa0fd2df6a10750a8b71ba21502bded`.
- Copyright (c) 2026 Simone Arpe.
- License copy is `vendor/ziggity/LICENSE` (full MIT license text).

`bliggity` is an unofficial fork and rewrite inspired by `ziggity`'s 5-panel layout, keybindings, 256-color theme defaults, author palette, rotating ASCII torus math (`src/donut.blood`, adapted from `src/donut.zig`), and benchmark script (`docs/bench/`).

## Blood compiler and packages

`bliggity` targets Blood `0.0.22` and declares 3 direct first-party packages in `package.blood` (locked in `package.lock`):

- `tui` (`pkg/tui`, with transitive `terminal`, `ansi`, `fuzzy`, `ui.doc`, and `ui.tokens`)
- `git` (`pkg/git`, with transitive `diff` and `walk`)
- `regex` (`pkg/regex`)

This summary is not legal advice. Check the license files under `vendor/` and your installed Blood toolchain before redistributing builds.
