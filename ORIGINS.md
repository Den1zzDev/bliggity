# Origins and third-party credits

`bliggity` is an unofficial fork and rewrite of [simoarpe/ziggity](https://github.com/simoarpe/ziggity) in [Blood](https://github.com/anomalyco/blood). It uses Blood projects from [maria-rcks](https://github.com/maria-rcks?tab=repositories).

## Upstream sources

| Component | Repository | Commit | License | License text | How it is used |
| --- | --- | --- | --- | --- | --- |
| `bit` | https://github.com/maria-rcks/bit | `a688328283290e2ff5feffcbcd27aa3997948c9f` | GPL-2.0-only (plus transitive LGPL-2.1-or-later, MIT, and Unicode; `jgit-edl.txt` retained for unvendored `wlib/histogram.blood`) | `vendor/bit/LICENSE`, `vendor/bit/THIRD-PARTY.md`, `vendor/bit/licenses/` | Vendored in `vendor/bit/lib/` (26 `namespace lib` files) as the in-process Git engine for repository discovery, object store, packed and loose refs, index, status diffing (`compare_index`, `compare_disk`, `find_renames`), commit history, ahead and behind counts, and `xdiff` (`lib.diff_lines`). |
| `bh` | https://github.com/maria-rcks/bh | `e3cfe9834e23c9dae782181a8e106f5a09ceb749` | MIT | `vendor/bh/LICENSE` | Vendored in `vendor/bh/json.blood` as the pure-Blood JSON parser (`bh.parse_json`) for GitHub and git.cafe pull request status output. |
| `ziggity` | https://github.com/simoarpe/ziggity | `e0d7f269afa0fd2df6a10750a8b71ba21502bded` | MIT | `vendor/ziggity/LICENSE` | Design, 5-panel layout, keybindings, 256-color palette, author palette, ASCII torus math (`src/donut.blood` adapted from `src/donut.zig`), and benchmark script (`docs/bench/`). |

Because `bliggity` includes code from `maria-rcks/bit` (GPL-2.0-only), the combined project is licensed under GPL-2.0-only (see [LICENSE](LICENSE)).
