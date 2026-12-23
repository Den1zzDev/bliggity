# Security policy

Both Blood (`0.0.20`) and `bliggity` (`0.1.0`) are experimental pre-1.0 software. Do not rely on `bliggity` in security-sensitive production workflows without independent review. Fixes land on `main` only.

## Reporting a vulnerability

Report memory safety issues, command-injection risks, config-trust bugs, or terminal escape-injection bugs privately:

1. Do not open a public issue or pull request.
2. Submit the report through GitHub Security Advisories or email `deniz@den1zz.dev`.
3. Include a description, reproduction steps, affected file paths, and a minimal proof of concept if you have one.
4. Wait for review and a coordinated fix before disclosing publicly.

## Security boundaries

### Config trust boundary

Like upstream `ziggity`, `bliggity` refuses to load `.ziggity.ini` from a repository's working tree because cloned branches can supply untrusted files. Only `BLIGGITY_CONFIG`, `ZIGGITY_CONFIG`, `<git_dir>/ziggity.ini`, and `<git_dir>/bliggity.ini` are loaded.

### Subprocess execution

Fallback mutations (`add`, `commit`, `checkout`, `merge`, `rebase`, `stash`, `fetch`, `pull`, `push`, `git apply`) and PR status checks (`BLIGGITY_BH` / `gh`) pass explicit `args: Vec<str>` arrays to `std.sys.Command` without invoking a shell. File arguments passed to `git add`, `git restore`, and `git checkout` are preceded by `--` to prevent option injection.

### Terminal output sanitization

Untrusted repository strings (file paths, branch names, commit subjects, stash messages, PR titles, command output, diff lines) render through `tui`'s `text_untrusted` and `single_line()` (powered by `terminal.push_sanitized`), stripping terminal escape hazards.

### Preview size limits

In-process diff previews skip known binary extensions and cap inline text previews at `512 KiB` (`MAX_PREVIEW_BLOB_BYTES`) to prevent runaway memory usage on large assets.

### Vendored code & Blood toolchain

- `vendor/bit/lib/` uses explicit `extern service` libc bindings declared in `package.blood` (`ffi.symbols`).
- Upstream Blood `0.0.20` marks its cryptography and TLS packages as unaudited and pre-alpha. `bliggity` does not perform cryptography or TLS directly; network operations delegate to system `git` or `bh`/`gh`.

## Known security gaps

- `apply_patch` writes a temporary patch file to `<repo_root>/.git/.bliggity_patch.tmp` and removes it afterward; a hard crash (`SIGKILL`) mid-apply can leave that file behind until manually deleted or overwritten.
- `load_commit_diff_in_process` checks blob size after decompressing a blob from `lib.Store` (bounded by `bit`'s `MOST = 256 MiB` limit). Streaming or header-only size checks would lower worst-case peak RAM on huge non-binary blobs.
- `config.blood` parses `editor_command`, `ai.command`, and `command.<key>` values in preparation for future feature parity; those commands are not executed in `0.1.0`.
- `load_pr_statuses` invokes `BLIGGITY_BH` or `gh` from `PATH` when called; ensure your `PATH` and `BLIGGITY_BH` point to trusted binaries.
