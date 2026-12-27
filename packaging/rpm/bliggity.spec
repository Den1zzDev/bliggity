%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none

Name:           bliggity
Version:        0.3.1
Release:        1%{?dist}
Summary:        Terminal UI for Git written in Blood

License:        GPL-2.0-only AND MIT AND LGPL-2.1-or-later AND Unicode-3.0
URL:            https://github.com/Den1zzDev/bliggity
Requires:       git

%description
Unofficial fork and rewrite of ziggity in Blood 0.0.25, using
maria-rcks/bit for in-process Git reads and maria-rcks/bh for
GitHub and git.cafe pull request JSON parsing. Ships as a static musl binary
with zero git subprocess forks on load or while idle.

%prep
%if 0%{!?src_dir:1}
%define src_dir %{_builddir}/bliggity-%{version}
%endif

%build
%if 0%{!?prebuilt_bin:1}
cd %{src_dir}
./build.sh
%endif

%install
rm -rf %{buildroot}
%if 0%{?prebuilt_bin:1}
install -Dm755 %{prebuilt_bin} %{buildroot}%{_bindir}/bliggity
%else
install -Dm755 %{src_dir}/dist/bliggity %{buildroot}%{_bindir}/bliggity
%endif
install -Dm644 %{src_dir}/packaging/man/bliggity.1 %{buildroot}%{_mandir}/man1/bliggity.1
install -Dm644 %{src_dir}/README.md %{buildroot}%{_docdir}/%{name}/README.md
install -Dm644 %{src_dir}/CHANGELOG.md %{buildroot}%{_docdir}/%{name}/CHANGELOG.md
install -Dm644 %{src_dir}/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/LICENSE
install -Dm644 %{src_dir}/NOTICE %{buildroot}%{_datadir}/licenses/%{name}/NOTICE
install -Dm644 %{src_dir}/ORIGINS.md %{buildroot}%{_datadir}/licenses/%{name}/ORIGINS.md
install -Dm644 %{src_dir}/THIRD_PARTY_LICENSES.md %{buildroot}%{_datadir}/licenses/%{name}/THIRD_PARTY_LICENSES.md
install -Dm644 %{src_dir}/vendor/bit/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/LICENSE
install -Dm644 %{src_dir}/vendor/bit/THIRD-PARTY.md %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/THIRD-PARTY.md
install -Dm644 %{src_dir}/vendor/bit/licenses/blood-MIT.txt %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/licenses/blood-MIT.txt
install -Dm644 %{src_dir}/vendor/bit/licenses/jgit-edl.txt %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/licenses/jgit-edl.txt
install -Dm644 %{src_dir}/vendor/bit/licenses/lgpl-2.1.txt %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/licenses/lgpl-2.1.txt
install -Dm644 %{src_dir}/vendor/bit/licenses/musl-MIT.txt %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/licenses/musl-MIT.txt
install -Dm644 %{src_dir}/vendor/bit/licenses/unicode.txt %{buildroot}%{_datadir}/licenses/%{name}/vendor/bit/licenses/unicode.txt
install -Dm644 %{src_dir}/vendor/bh/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/vendor/bh/LICENSE
install -Dm644 %{src_dir}/vendor/ziggity/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/vendor/ziggity/LICENSE

%files
%doc %{_docdir}/%{name}/README.md
%doc %{_docdir}/%{name}/CHANGELOG.md
%license %{_datadir}/licenses/%{name}/LICENSE
%license %{_datadir}/licenses/%{name}/NOTICE
%license %{_datadir}/licenses/%{name}/ORIGINS.md
%license %{_datadir}/licenses/%{name}/THIRD_PARTY_LICENSES.md
%license %{_datadir}/licenses/%{name}/vendor/bit/LICENSE
%license %{_datadir}/licenses/%{name}/vendor/bit/THIRD-PARTY.md
%license %{_datadir}/licenses/%{name}/vendor/bit/licenses/blood-MIT.txt
%license %{_datadir}/licenses/%{name}/vendor/bit/licenses/jgit-edl.txt
%license %{_datadir}/licenses/%{name}/vendor/bit/licenses/lgpl-2.1.txt
%license %{_datadir}/licenses/%{name}/vendor/bit/licenses/musl-MIT.txt
%license %{_datadir}/licenses/%{name}/vendor/bit/licenses/unicode.txt
%license %{_datadir}/licenses/%{name}/vendor/bh/LICENSE
%license %{_datadir}/licenses/%{name}/vendor/ziggity/LICENSE
%{_bindir}/bliggity
%{_mandir}/man1/bliggity.1*

%changelog
* Sun Dec 27 2026 Den1zz <deniz@den1zz.dev> - 0.3.1-1
- 0.3.1: upgrade Blood toolchain and locked pkg/tui dependencies from 0.0.22 to
  0.0.25.

* Sun Dec 27 2026 Den1zz <deniz@den1zz.dev> - 0.3.0-1
- 0.3.0: direct ld.lld full-LTO build pipeline (smaller static binary, faster
  first-frame load, lower RSS), unused dependency removal, in-process
  log_order and merge-base-aware unpushed commits, read_blob_capped, raw-byte
  O_NOFOLLOW unlink, shell-free gh token login, non-blocking mutations and
  hooks, responsive modals, dynamic Help overlay, CommandLog output viewer,
  per-lane DAG colors, PrState-colored badges, CLI -C/PATH support, nested
  .gitignore/exclude support, XDG atomic recent repos, OSC 52 cap and
  tmux/screen passthrough, CRLF conflict preservation, shift+ keybinding
  enforcement, staging drag-to-copy fixes, and 26 tests.

* Fri Dec 25 2026 Den1zz <deniz@den1zz.dev> - 0.2.0-1
- 0.2.0: interactive rebase execution, per-block conflict resolver, operation
  continue/abort, background worker thread, UTF-8/paste input, raw non-UTF-8
  path mutations, reflog undo picker/redo, amend hook and full message prefill,
  remote/tag actions, mouse click-focus/drag-copy, GitHub/git.cafe CLI login,
  lazy PR badges, editor/custom-command/keymap wiring, optional auto-fetch and
  AI commit drafts, clean terminal suspend/reopen, and theoretical (untested)
  macOS source-build portability.

* Wed Dec 23 2026 Den1zz <deniz@den1zz.dev> - 0.1.0-1
- Initial Linux RPM packaging (static musl x86_64 binary).
