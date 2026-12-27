# Security policy

Both Blood `0.0.25` and `bliggity 0.3.1` are pre-1.0 software. Do not rely on `bliggity` in security-sensitive production workflows without independent review. Fixes land on `main` only.

## Reporting a vulnerability

Report memory safety issues, command-injection risks, config-trust bugs, credential leaks, or terminal escape-injection bugs privately:

1. Do not open a public issue or pull request.
2. Submit the report through GitHub Security Advisories or email `deniz@den1zz.dev`.
3. Include a description, reproduction steps, affected file paths, and a minimal proof of concept if you have one.
4. Wait for review and a coordinated fix before disclosing publicly.

## Security boundaries

### Config trust boundary

Like upstream `ziggity`, `bliggity` refuses to load `.ziggity.ini` or `.bliggity.ini` from a repository working tree because cloned branches can supply untrusted files. Only `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, `<git_dir>/ziggity.ini`, and `<git_dir>/bliggity.ini` are loaded. Treat these files as trusted user configuration because `command.<key>`, `editor_command`, `editor_preset`, and `ai.command` execute shell commands.

### Subprocess execution

Internal Git mutations, network operations, PR and status queries (`gh`, `cafe`), the full-screen graph (`git log --graph`), and marked branch diffs (`git diff A...B --`) pass explicit `args: Vec<str>` arrays to `std.sys.Command` without a shell. Refs, remotes, tags, and remote URLs starting with `-` or containing CR, LF, or NUL are rejected by `is_safe_ref_arg`, and `--` separates flags from operands where supported. Ordinary UTF-8 file arguments follow `--`. Non-UTF-8 paths use a `0600` `--pathspec-from-file --pathspec-file-nul` temp file created with `O_CREAT|O_EXCL` inside `git_dir` and deleted after use. Untracked raw-path deletion uses `unlink_repo_file_nofollow` (`DirFd.open_dir_at_nofollow_bytes`, `open_at_bytes`, `unlink_at_bytes`).

Interactive rebase todo files and reword messages use `write_private_temp` (`O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC`, mode `0600`, retrying up to 8 times on `EEXIST` with a nonce-scoped filename) inside `git_dir`. The hidden `--rebase-editor` mode validates the numeric nonce and hexadecimal commit hash, opens the message file with `O_NOFOLLOW` and `S_ISREG`, and bounds reads with `read_regular_file_nofollow` (`4 MiB`).

Repository file previews and the conflict resolver enforce `is_safe_repo_rel_path` (rejecting leading `/`, `..`, `.`, `\`, `:`, NUL, and `.git`), traverse parent directories with `O_DIRECTORY|O_NOFOLLOW`, verify regular files (`S_ISREG`), and fail closed on `lstat`/`openat` errors. Symlinks in diff previews display their `readlink` target instead of reading the target file.

User-configured `command.<key>`, `editor_command`, and `ai.command` run in the repository root through `std.sys.shell_command` (`sh -c`). The repository `prepare-commit-msg` hook runs through `git hook run --ignore-missing`. Interactive terminal editors and CLI login commands close `terminal.Host` (restoring cooked termios and leaving alt screen) and run with `own_group: false` so they inherit the controlling terminal cleanly before `bliggity` reopens `terminal.Host` (and on quit, `terminal.Host` closes before joining the worker thread). Git's `GIT_SEQUENCE_EDITOR` and `GIT_EDITOR` for interactive rebase invoke `bliggity`'s own executable path (resolved via `/proc/self/exe` on Linux or `_NSGetExecutablePath` with cwd fallback for relative paths on macOS, shell-quoted) with hidden `--sequence-editor` and `--rebase-editor` modes.

### Credentials and authentication

`bliggity` never writes tokens to `.git/config`, INI configuration, or repository files. GitHub and git.cafe login delegate to `gh` and `cafe`. The token fallback pipes the secret to `gh auth login --with-token` or `git credential approve` on stdin, never argv. The token dialog displays bullets and clears its buffer on submit, cancel, or escape. Token values never enter command logs, toasts, or error output.

Host detection and PR URL validation both enforce `is_valid_host`, which allows only `github.com`, `*.ghe.com`, `git.cafe`, and `*.git.cafe` (non-empty wildcard prefix, blocking control bytes and `bit`-unescaped newlines). Owner/repo slugs pass `is_valid_slug` before `cafe api` URL interpolation, and `git credential approve` refuses CR, LF, and NUL in hosts and tokens. PR URLs passed to the browser opener (`xdg-open --` on Linux, `open` on macOS, `termux-open-url` on Termux) must use `https://` with an allowlisted forge host, port `1..=65535` when specified, no userinfo, and no control bytes. Compare fallback URLs percent-encode the branch name. Keep `PATH` trusted because `git`, `gh`, and `cafe` resolve from `PATH`.

### Terminal output sanitization

Repository strings (file paths, branch names, commit subjects, stash messages, pull request titles, command output, diff lines, repository name, root path, file filter queries, and modal titles and messages) render through `tui`'s `text_untrusted` and `single_line()`, which strip terminal escape hazards via `terminal.push_sanitized`. `is_text_scalar` and `sanitize_paste` drop C0 controls, DEL (`0x7F`), C1 controls (`0x80..=0x9F`), surrogates, and BiDi override/isolate controls (`0x202A..=0x202E`, `0x2066..=0x2069`).

### Preview size limits

In-process diff previews skip known binary extensions (including tracked, staged, and commit blobs), check disk and untracked file metadata with `lstat` (failing closed and requiring `S_ISREG`) before reading with `O_NOFOLLOW`, check loose/pack blob headers via `read_blob_capped` before full decompression, and cap inline text previews at `512 KiB` (`MAX_PREVIEW_BLOB_BYTES`). Reflog, stash, config, and AI instruction reads use `read_regular_file_nofollow` with explicit byte caps.

### Vendored code and Blood toolchain

- `package.blood` declares only `tui` (plus its transitive `pkg/tui` deps) and the needed libc symbols for `vendor/bit/lib/io.blood` plus target-gated `@target(os: "macos")` `_NSGetExecutablePath`. Unused `git`, `regex`, `diff`, `walk` deps were removed in `0.3.0`; unused `execv`, `umask`, and `unsetenv` symbols were removed in `0.2.0`.
- Blood `0.0.25` marks its cryptography and TLS packages as unaudited and pre-alpha. `bliggity` executes no Blood cryptography or TLS code. Network operations delegate to system `git`, `gh`, or `cafe`.
- Background jobs run on one worker thread for the lifetime of the TUI using `std.sync.Channel` and wake the UI through `WakeChannel`. Results apply on the UI thread.

## Known security gaps

- `apply_patch_bytes` and raw-path helpers write exclusive `O_CREAT|O_EXCL` `0600` temp files inside `git_dir` and delete them after use. A hard crash (`SIGKILL`) mid-operation can leave a temp file behind until you remove it.
- `read_blob_capped` checks loose headers via prefix inflate and non-delta pack entry sizes before full decompression; delta pack chains still follow `bit`'s `MOST = 256 MiB` bound.
- Quitting while a background job (such as a slow fetch) is active waits for the worker to finish the command rather than leaving a child process running.
- `git.cafe` PR badges require the `cafe` CLI; the token fallback stores a Git credential and does not configure `cafe`. Token fallback for git.cafe requires a configured Git credential helper.
- `bit`'s `compare_disk` refuses non-UTF-8 index paths, so a repository containing such a tracked file reports partial status (`partial worktree diff: unsupported repository feature`). Staging and restore operations on those paths still work when selected.
- `build.sh` on Linux produces a non-PIE static musl binary (`-fno-pic -static`, `-Wl,-z,noexecstack -Wl,-z,norelro`). It has no dynamic GOT, though the main executable image does not receive PIE ASLR.
- macOS code paths (`_NSGetExecutablePath`, `open`, `blood build`, BSD-safe shell scripts) are untested because the maintainer does not own a Mac and has no way to test them. `vendor/bit/lib/repo.blood` also bails out if `/var/db/xcode_select_link` points to full `Xcode.app` rather than Command Line Tools.
- GitHub Actions workflows use a shared `.github/actions/setup-blood` action with SHA-256 verification and caching, pinned `ubuntu-24.04` runners, and rolling `fedora:latest` / `archlinux:latest` packaging containers; `packaging/arch/PKGBUILD` uses `sha256sums=('SKIP')`. Release publishing scopes `contents: write` to `publish-release` and passes inputs/outputs through `env:` with regex validation.
