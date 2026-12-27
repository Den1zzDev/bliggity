# Authentication and forge integration

`bliggity` delegates forge authentication to the host CLIs that already manage credentials instead of embedding a credential manager. This matches the split T3 Code uses between forge API credentials and Git transport credentials:

- **GitHub**: `gh` manages OAuth login, keyring or `hosts.yml` storage, token refresh, and the HTTPS Git credential helper (`gh auth setup-git --hostname <host>`).
- **git.cafe**: `cafe` manages browser/device login (`cafe auth login`), the Git HTTP credential helper (`cafe auth http setup`), and authenticated PR API calls (`cafe api`).
- **Git transport**: SSH keys and existing Git credential helpers keep working unchanged. When no CLI is installed, the token fallback stores a credential through `git credential approve` scoped to the host, never in `.git/config` or `bliggity.ini`.

## Login flow (`L`)

Press `L` to detect the repository's `origin` (or first recognized remote) and open the login menu:

1. **Sign in with `gh` or `cafe`**: suspends the TUI (closing `terminal.Host` to restore cooked mode), runs the CLI login command followed by Git credential helper setup, reopens the TUI, and requests PR badges.
2. **Paste a personal access token**: opens a masked input modal that clears its buffer on submit or cancel. For GitHub with `gh` installed, the token is piped on stdin to `gh auth login --with-token` and chained directly to `gh auth setup-git` as two explicit argv commands (no `sh -c`). Otherwise, and for git.cafe, the token is piped on stdin to `git credential approve` with `protocol=https`.
3. **Check login status**: runs `gh auth status --hostname <host>` or `cafe auth status --json` and displays the output in the command output viewer.

## Pull request badges

PR badges load lazily once in the background the first time you open Branches (or when you press `R`). Startup and idle loops perform zero network requests and zero `git` subprocesses. When no supported forge remote or CLI is present, the fetch is skipped.

- GitHub: `gh pr list --state open --limit 100 --json number,title,headRefName,state,isDraft,isCrossRepository,url` (fork PRs where `isCrossRepository` is true are filtered out).
- git.cafe: `cafe api /repos/{owner}/{repo}/pulls?limit=100` (supports nested subgroups on `git.cafe` / `*.git.cafe` only; JSON `{items:[...]}` parsed in pure Blood via `maria-rcks/bh` in `src/prstatus.blood`).

Press `o` or `G` on a local branch to open its PR (or the forge compare page, including `/tree/<branch>` on git.cafe) using `xdg-open` on Linux, `open` on macOS (untested; the maintainer does not own a Mac), or `termux-open-url` on Termux.

## Security guarantees

- Tokens never enter argv, configuration files, repository files, command logs, or error toasts. The token modal displays bullets only.
- Host detection and PR URL validation both call `is_valid_host`, which allows only `github.com`, `*.ghe.com`, `git.cafe`, and `*.git.cafe` (non-empty wildcard prefix). It rejects control bytes (including `bit`-unescaped `\n` in `.git/config`), uppercase or non-DNS labels, ports, paths, and lookalikes such as `github.evil.example`.
- Owner and repository slugs must pass `is_valid_slug` before `cafe api` path construction. `git credential approve` rejects CR, LF, and NUL in both host and token.
- PR URLs must use `https://` with an allowlisted forge host, port `1..=65535` when specified, no userinfo, and no control bytes (`is_valid_pr_url`). `xdg-open` receives `--` before the URL on Linux; `open` on macOS and `termux-open-url` on Termux receive the validated `https://` URL directly. Compare fallback URLs percent-encode the branch name.
- Auth commands run through the background worker thread and signal `WakeChannel.waker().wake()` on completion so the UI redraws without polling.
- `gh`, `cafe`, and `git` resolve from `PATH` using `std.sys.Fs.stat` checking for a regular file with an execute bit (`0o111`), rejecting broken symlinks and non-executable files; keep `PATH` trusted. No OAuth client secret or model key ships in `bliggity`.

## References studied

- T3 Code (`pingdotgg/t3code`) source-control auth: `GitHubCredentials.ts`, `GitHubAppSignIn.ts`, `GitHubRequestPolicy.ts`, `GitCafeCredentials.ts`, `GitCafeApi.ts`, `gitCafeHosts.ts`, and `ServerSecretStore.ts`.
- `gh` CLI auth device flow and `gh auth git-credential`, `cafe` CLI (`auth login`, `auth http setup`, `api`), the `git credential` protocol, `ziggity`'s `gh`/`glab` PR loader and askpass design, `lazygit`'s `gh auth token` resolution, and `gitui`'s credential helper usage.
- Blood `0.0.25` ecosystem packages: `std.sync.Channel`, `terminal.WakeChannel`/`Waker`, and `pkg/watch` (a future option for zero-subprocess refresh). Blood's HTTP/TLS stack was skipped for default auth because Blood `0.0.25` marks it pre-alpha and unaudited.
