# Origins & Third-Party Credits

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood), powered by Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories).

## Upstream Sources

| Component | Repository | Commit | License | License text | How it is used |
|---|---|---|---|---|---|
| **bit** | https://github.com/maria-rcks/bit | `5ab98c4a4b3e4627a1c8e95f6e2dd606a135ba73` | GPL-2.0-only (plus transitive LGPL-2.1-or-later / MIT / Unicode) | `vendor/bit/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/` | Vendored in `vendor/bit/lib/` (40 files) as our in-process Git engine: repo discovery, object store, packed/loose refs, index, status diffing (`compare_index`, `compare_disk`, `find_renames`), commit history, ahead/behind, and `xdiff` (`lib.diff_lines`). |
| **bh** | https://github.com/maria-rcks/bh | `97b69b83da1951d8c8120103da6900268db48de2` | MIT | `vendor/bh/LICENSE` | Vendored in `vendor/bh/json.blood` as our pure-Blood JSON parser (`bh.parse_json`) for GitHub PR status output. |
| **ziggity** | https://github.com/simoarpe/ziggity | `e0d7f269afa0fd2df6a10750a8b71ba21502bded` | MIT | `vendor/ziggity/LICENSE` | Design, UX, 5-panel layout, keybindings, 256-color palette, author palette, ASCII donut math (`src/donut.blood` adapted from `src/donut.zig`), and benchmark harness (`docs/bench/`). |

Because `bliggity` includes code from `maria-rcks/bit` (GPL-2.0-only), the combined project is licensed under **GPL-2.0-only** (see [LICENSE](LICENSE)).
