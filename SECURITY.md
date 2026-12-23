# Security policy

Both Blood `0.0.20` and `bliggity 0.1.0` are pre-1.0 software. Do not rely on `bliggity` in security-sensitive production workflows without independent review. Fixes land on `main` only.

## Reporting a vulnerability

Report memory safety issues, command-injection risks, config-trust bugs, or terminal escape-injection bugs privately:

1. Do not open a public issue or pull request.
2. Submit the report through GitHub Security Advisories or email `deniz@den1zz.dev`.
3. Include a description, reproduction steps, affected file paths, and a minimal proof of concept if you have one.
4. Wait for review and a coordinated fix before disclosing publicly.

## Security boundaries

### Config trust boundary

Like upstream `ziggity`, `bliggity` refuses to load `.ziggity.ini` from a repository working tree because cloned branches can supply untrusted files. Only `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, `<git_dir>/ziggity.ini`, and `<git_dir>/bliggity.ini` are loaded.

### Subprocess execution

Fallback commands (`add`, `restore`, `commit`, `checkout`, `branch -D`, `merge`, `rebase`, `revert`, `cherry-pick`, `reset`, `stash`, `fetch`, `pull`, `push`, `git apply`, `git log --graph`, and `git diff A...B`) and pull request status checks (`BLIGGITY_BH` or `gh`) pass explicit `args: Vec<str>` arrays to `std.sys.Command` without invoking a shell. File arguments passed to `git add`, `git restore`, and `git checkout` are preceded by `--` to prevent option injection.

### Terminal output sanitization

Repository strings (file paths, branch names, commit subjects, stash messages, pull request titles, command output, diff lines, repository name, root path, and modal titles and messages) render through `tui`'s `text_untrusted` and `single_line()`, which uses `terminal.push_sanitized` to strip terminal escape hazards.

### Preview size limits

In-process diff previews skip known binary extensions, check disk and untracked file sizes with `stat` before reading, and cap inline text previews at `512 KiB` (`MAX_PREVIEW_BLOB_BYTES`).

### Vendored code and Blood toolchain

- `vendor/bit/lib/` uses explicit `extern service` libc bindings declared in `package.blood` (`ffi.symbols`).
- Upstream Blood `0.0.20` marks its cryptography and TLS packages as unaudited and pre-alpha. `bliggity` does not run cryptography or TLS code itself. Network operations delegate to system `git` or `bh`/`gh`.

## Known security gaps

- `apply_patch_bytes` writes an exclusive `O_CREAT|O_EXCL` `0600` temp file inside `git_dir` (`.bliggity_patch_<nonce>.tmp`) and deletes it via `defer`. A hard crash (`SIGKILL`) mid-apply can leave that file behind until you remove it manually.
- `load_commit_diff_in_process` checks blob size after decompressing a blob from `lib.Store`, which is bounded by `bit`'s `MOST = 256 MiB` limit. Streaming or header-only size checks would lower worst-case peak RAM on huge non-binary blobs.
- `config.blood` parses `editor_command`, `ai.command`, and `command.<key>` values for future parity. `bliggity 0.1.0` does not execute them.
- `load_pr_statuses` runs `BLIGGITY_BH` or `gh` from `PATH` when called. It is not called automatically in `0.1.0`. Make sure `PATH` and `BLIGGITY_BH` point to trusted binaries.
