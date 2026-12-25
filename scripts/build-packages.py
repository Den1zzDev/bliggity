#!/usr/bin/env python3
"""Build Linux x86_64 release packages for bliggity: .deb, .rpm, .pkg.tar.zst, and .tar.gz.

Prefers native tools when available (dpkg-deb, rpmbuild, makepkg).
When dpkg-deb or rpmbuild are absent, builds spec-compliant .deb (ar + tar.xz)
and .rpm (RPM v4 lead + signature header + main header + gzip newc CPIO) files
directly in Python using only the standard library.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import lzma
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

LICENSE_FILES = [
    "LICENSE",
    "NOTICE",
    "ORIGINS.md",
    "THIRD_PARTY_LICENSES.md",
    "vendor/bit/LICENSE",
    "vendor/bit/THIRD-PARTY.md",
    "vendor/bit/licenses/blood-MIT.txt",
    "vendor/bit/licenses/jgit-edl.txt",
    "vendor/bit/licenses/lgpl-2.1.txt",
    "vendor/bit/licenses/musl-MIT.txt",
    "vendor/bit/licenses/unicode.txt",
    "vendor/bh/LICENSE",
    "vendor/ziggity/LICENSE",
]

DOC_FILES = [
    "README.md",
    "CHANGELOG.md",
]

SUMMARY = "Terminal UI for Git written in Blood"
DESCRIPTION = (
    "Unofficial fork and rewrite of ziggity in Blood 0.0.20, using\n"
    "maria-rcks/bit for in-process Git reads and maria-rcks/bh for\n"
    "GitHub and git.cafe pull request JSON parsing. Ships as a static musl binary\n"
    "with zero git subprocess forks on load or while idle."
)
URL = "https://github.com/Den1zzDev/bliggity"
LICENSE_SPDX = "GPL-2.0-only AND MIT AND LGPL-2.1-or-later AND Unicode-3.0"
MAINTAINER = "Den1zz <deniz@den1zz.dev>"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def gzip_deterministic(data: bytes) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(data)
    return buf.getvalue()


def copy_install(src: Path, dst: Path, mode: int) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    os.chmod(dst, mode)


def add_tar_dir(tf: tarfile.TarFile, arcname: str, mtime: int) -> None:
    ti = tarfile.TarInfo(arcname)
    ti.type = tarfile.DIRTYPE
    ti.mode = 0o755
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = mtime
    tf.addfile(ti)


def add_tar_file(tf: tarfile.TarFile, arcname: str, data: bytes, mode: int, mtime: int) -> None:
    ti = tarfile.TarInfo(arcname)
    ti.type = tarfile.REGTYPE
    ti.size = len(data)
    ti.mode = mode
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = mtime
    tf.addfile(ti, io.BytesIO(data))


def build_tarball(root: Path, binary: Path, out_dir: Path, version: str, mtime: int) -> Path:
    stem = f"bliggity-{version}-linux-x86_64"
    out = out_dir / f"{stem}.tar.gz"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as tf:
        seen_dirs: set[str] = set()

        def ensure_dirs(rel_path: str) -> None:
            parts = rel_path.split("/")
            for i in range(1, len(parts)):
                d = "/".join(parts[:i])
                if d not in seen_dirs:
                    seen_dirs.add(d)
                    add_tar_dir(tf, d, mtime)

        def put(rel: str, data: bytes, mode: int) -> None:
            full = f"{stem}/{rel}"
            ensure_dirs(full)
            add_tar_file(tf, full, data, mode, mtime)

        put("bliggity", binary.read_bytes(), 0o755)
        put("bliggity.1", (root / "packaging/man/bliggity.1").read_bytes(), 0o644)
        for f in DOC_FILES + LICENSE_FILES:
            put(f, (root / f).read_bytes(), 0o644)

    out.write_bytes(gzip_deterministic(buf.getvalue()))
    print(f"built tarball: {out} ({out.stat().st_size} bytes)")
    return out


def ar_member(name: str, data: bytes, mtime: int) -> bytes:
    # Standard SysV/GNU/Debian ar member header: 60 bytes, 2-byte alignment padding.
    header = (
        f"{name:<16}"
        f"{mtime:<12}"
        f"{0:<6}"
        f"{0:<6}"
        f"{'100644':<8}"
        f"{len(data):<10}"
        "`\n"
    ).encode("ascii")
    assert len(header) == 60
    pad = b"\n" if (len(data) % 2) == 1 else b""
    return header + data + pad


def build_deb_entries(root: Path, binary: Path) -> list[tuple[str, bytes, int]]:
    entries: list[tuple[str, bytes, int]] = [
        ("usr/bin/bliggity", binary.read_bytes(), 0o755),
        (
            "usr/share/man/man1/bliggity.1.gz",
            gzip_deterministic((root / "packaging/man/bliggity.1").read_bytes()),
            0o644,
        ),
        (
            "usr/share/doc/bliggity/copyright",
            (root / "packaging/debian/copyright").read_bytes(),
            0o644,
        ),
        (
            "usr/share/doc/bliggity/changelog.Debian.gz",
            gzip_deterministic((root / "packaging/debian/changelog").read_bytes()),
            0o644,
        ),
    ]
    for f in DOC_FILES:
        entries.append((f"usr/share/doc/bliggity/{f}", (root / f).read_bytes(), 0o644))
    for f in LICENSE_FILES:
        entries.append((f"usr/share/doc/bliggity/licenses/{f}", (root / f).read_bytes(), 0o644))
    return sorted(entries, key=lambda item: item[0])


def build_deb(root: Path, binary: Path, out_dir: Path, version: str, release: str, mtime: int) -> Path:
    out = out_dir / f"bliggity_{version}-{release}_amd64.deb"
    entries = build_deb_entries(root, binary)
    installed_bytes = sum(len(data) for _, data, _ in entries)
    installed_kib = max(1, (installed_bytes + 1023) // 1024)

    control_text = (
        f"Package: bliggity\n"
        f"Version: {version}-{release}\n"
        f"Section: vcs\n"
        f"Priority: optional\n"
        f"Architecture: amd64\n"
        f"Installed-Size: {installed_kib}\n"
        f"Maintainer: {MAINTAINER}\n"
        f"Depends: git\n"
        f"Homepage: {URL}\n"
        f"Description: {SUMMARY}\n"
        + "\n".join(f" {line}" for line in DESCRIPTION.splitlines())
        + "\n"
    )
    md5sums_text = "".join(f"{md5_bytes(data)}  {rel}\n" for rel, data, _ in entries)

    if shutil.which("dpkg-deb"):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "pkg"
            (stage / "DEBIAN").mkdir(parents=True)
            (stage / "DEBIAN/control").write_text(control_text, encoding="utf-8")
            (stage / "DEBIAN/md5sums").write_text(md5sums_text, encoding="utf-8")
            for rel, data, mode in entries:
                dst = stage / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                os.chmod(dst, mode)
            subprocess.run(
                ["dpkg-deb", "--root-owner-group", "--build", str(stage), str(out)],
                check=True,
            )
        print(f"built deb (native dpkg-deb): {out} ({out.stat().st_size} bytes)")
        return out

    # Pure-Python Debian binary package builder (ar + control.tar.xz + data.tar.xz).
    control_tar_buf = io.BytesIO()
    with tarfile.open(fileobj=control_tar_buf, mode="w", format=tarfile.GNU_FORMAT) as tf:
        add_tar_dir(tf, ".", mtime)
        add_tar_file(tf, "./control", control_text.encode("utf-8"), 0o644, mtime)
        add_tar_file(tf, "./md5sums", md5sums_text.encode("utf-8"), 0o644, mtime)
    control_tar_xz = lzma.compress(control_tar_buf.getvalue(), format=lzma.FORMAT_XZ, preset=6)

    data_tar_buf = io.BytesIO()
    with tarfile.open(fileobj=data_tar_buf, mode="w", format=tarfile.GNU_FORMAT) as tf:
        seen_dirs: set[str] = {"."}
        add_tar_dir(tf, ".", mtime)
        for rel, data, mode in entries:
            parts = rel.split("/")
            for i in range(1, len(parts)):
                d = "./" + "/".join(parts[:i])
                if d not in seen_dirs:
                    seen_dirs.add(d)
                    add_tar_dir(tf, d, mtime)
            add_tar_file(tf, f"./{rel}", data, mode, mtime)
    data_tar_xz = lzma.compress(data_tar_buf.getvalue(), format=lzma.FORMAT_XZ, preset=6)

    deb_bytes = (
        b"!<arch>\n"
        + ar_member("debian-binary", b"2.0\n", mtime)
        + ar_member("control.tar.xz", control_tar_xz, mtime)
        + ar_member("data.tar.xz", data_tar_xz, mtime)
    )
    out.write_bytes(deb_bytes)
    print(f"built deb (pure-python ar/tar.xz): {out} ({out.stat().st_size} bytes)")
    return out


# RPM header types
RPM_INT16_TYPE = 3
RPM_INT32_TYPE = 4
RPM_STRING_TYPE = 6
RPM_BIN_TYPE = 7
RPM_STRING_ARRAY_TYPE = 8
RPM_I18NSTRING_TYPE = 9

# RPM dependency sense flags
RPMSENSE_LESS = 1 << 1
RPMSENSE_EQUAL = 1 << 3
RPMSENSE_RPMLIB = 1 << 24


def _align_store(buf: bytearray, alignment: int) -> None:
    rem = len(buf) % alignment
    if rem:
        buf.extend(b"\x00" * (alignment - rem))


def build_rpm_header(region_tag: int, entries: list[tuple[int, int, object]]) -> bytes:
    """Serialize an RPM v4 immutable header with entries sorted by tag."""
    sorted_entries = sorted(entries, key=lambda item: item[0])
    index_records: list[tuple[int, int, int, int]] = []
    store = bytearray()

    for tag, typ, val in sorted_entries:
        if typ == RPM_INT16_TYPE:
            vals = list(val)  # type: ignore[arg-type]
            _align_store(store, 2)
            offset = len(store)
            for v in vals:
                store.extend(struct.pack(">H", v))
            count = len(vals)
        elif typ == RPM_INT32_TYPE:
            vals = list(val)  # type: ignore[arg-type]
            _align_store(store, 4)
            offset = len(store)
            for v in vals:
                store.extend(struct.pack(">I", v))
            count = len(vals)
        elif typ in (RPM_STRING_TYPE, RPM_I18NSTRING_TYPE):
            s = str(val).encode("utf-8") + b"\x00"
            offset = len(store)
            store.extend(s)
            count = 1
        elif typ == RPM_BIN_TYPE:
            b = bytes(val)  # type: ignore[arg-type]
            offset = len(store)
            store.extend(b)
            count = len(b)
        elif typ == RPM_STRING_ARRAY_TYPE:
            items = list(val)  # type: ignore[arg-type]
            offset = len(store)
            for item in items:
                store.extend(str(item).encode("utf-8") + b"\x00")
            count = len(items)
        else:
            raise ValueError(f"unsupported RPM tag type {typ}")
        index_records.append((tag, typ, offset, count))

    nindex = len(index_records) + 1
    trailer_offset = len(store)
    trailer_neg_off = -(nindex * 16)
    store.extend(struct.pack(">iiii", region_tag, RPM_BIN_TYPE, trailer_neg_off, 16))

    header = bytearray()
    header.extend(b"\x8e\xad\xe8\x01\x00\x00\x00\x00")
    header.extend(struct.pack(">II", nindex, len(store)))
    header.extend(struct.pack(">IIII", region_tag, RPM_BIN_TYPE, trailer_offset, 16))
    for tag, typ, offset, count in index_records:
        header.extend(struct.pack(">IIII", tag, typ, offset, count))
    header.extend(store)
    return bytes(header)


def build_newc_cpio(entries: list[tuple[str, bytes, int]], mtime: int) -> bytes:
    """Build an SVR4 newc CPIO archive with directory entries and TRAILER!!!."""
    out = bytearray()
    seen_dirs: set[str] = set()
    ino = 1

    def write_entry(name: str, mode: int, data: bytes) -> None:
        nonlocal ino
        ino += 1
        name_b = name.encode("utf-8") + b"\x00"
        hdr = (
            f"070701"
            f"{ino:08x}"
            f"{mode:08x}"
            f"{0:08x}"
            f"{0:08x}"
            f"{2 if stat.S_ISDIR(mode) else 1:08x}"
            f"{mtime:08x}"
            f"{len(data):08x}"
            f"{0:08x}"
            f"{0:08x}"
            f"{0:08x}"
            f"{0:08x}"
            f"{len(name_b):08x}"
            f"{0:08x}"
        ).encode("ascii")
        assert len(hdr) == 110
        out.extend(hdr)
        out.extend(name_b)
        while len(out) % 4 != 0:
            out.append(0)
        out.extend(data)
        while len(out) % 4 != 0:
            out.append(0)

    for rel, data, mode in sorted(entries, key=lambda item: item[0]):
        parts = rel.split("/")
        for i in range(1, len(parts)):
            d = "./" + "/".join(parts[:i])
            if d not in seen_dirs:
                seen_dirs.add(d)
                write_entry(d, stat.S_IFDIR | 0o755, b"")
        write_entry(f"./{rel}", stat.S_IFREG | mode, data)

    # End-of-archive marker
    trailer = b"TRAILER!!!\x00"
    hdr = (
        f"070701"
        f"{0:08x}{0:08x}{0:08x}{0:08x}{1:08x}{0:08x}{0:08x}"
        f"{0:08x}{0:08x}{0:08x}{0:08x}{len(trailer):08x}{0:08x}"
    ).encode("ascii")
    out.extend(hdr)
    out.extend(trailer)
    while len(out) % 4 != 0:
        out.append(0)
    return bytes(out)


def build_rpm(root: Path, binary: Path, out_dir: Path, version: str, release: str, mtime: int) -> Path:
    out = out_dir / f"bliggity-{version}-{release}.x86_64.rpm"

    if shutil.which("rpmbuild"):
        with tempfile.TemporaryDirectory() as tmp:
            topdir = Path(tmp) / "rpmbuild"
            for sub in ("BUILD", "BUILDROOT", "RPMS", "SOURCES", "SPECS", "SRPMS"):
                (topdir / sub).mkdir(parents=True)
            spec_src = (root / "packaging/rpm/bliggity.spec").read_text(encoding="utf-8")
            spec_text = re.sub(r"^Version:\s*.*$", f"Version:        {version}", spec_src, count=1, flags=re.M)
            spec_text = re.sub(r"^Release:\s*.*$", f"Release:        {release}%{{?dist}}", spec_text, count=1, flags=re.M)
            spec = topdir / "SPECS/bliggity.spec"
            spec.write_text(spec_text, encoding="utf-8")
            subprocess.run(
                [
                    "rpmbuild",
                    "-bb",
                    "--define",
                    f"_topdir {topdir}",
                    "--define",
                    f"src_dir {root}",
                    "--define",
                    f"prebuilt_bin {binary}",
                    str(spec),
                ],
                check=True,
            )
            built = sorted((topdir / "RPMS/x86_64").glob("*.rpm"))
            if not built:
                raise RuntimeError("rpmbuild did not produce an x86_64 RPM")
            shutil.copyfile(built[0], out)
        print(f"built rpm (native rpmbuild): {out} ({out.stat().st_size} bytes)")
        return out

    # Pure-Python RPM v4 builder (lead + signature header + main header + gzip newc CPIO).
    entries: list[tuple[str, bytes, int]] = [
        ("usr/bin/bliggity", binary.read_bytes(), 0o755),
        (
            "usr/share/man/man1/bliggity.1.gz",
            gzip_deterministic((root / "packaging/man/bliggity.1").read_bytes()),
            0o644,
        ),
    ]
    for f in DOC_FILES:
        entries.append((f"usr/share/doc/bliggity/{f}", (root / f).read_bytes(), 0o644))
    for f in LICENSE_FILES:
        entries.append((f"usr/share/licenses/bliggity/{f}", (root / f).read_bytes(), 0o644))
    entries.sort(key=lambda item: item[0])

    dirnames: list[str] = []
    dir_to_idx: dict[str, int] = {}
    basenames: list[str] = []
    dirindexes: list[int] = []
    filesizes: list[int] = []
    filemodes: list[int] = []
    filerdevs: list[int] = []
    filemtimes: list[int] = []
    filedigests: list[str] = []
    filelinktos: list[str] = []
    fileflags: list[int] = []
    filelangs: list[str] = []
    fileusers: list[str] = []
    filegroups: list[str] = []
    fileverify: list[int] = []
    fileinodes: list[int] = []
    filedevices: list[int] = []
    filecolors: list[int] = []
    fileclass: list[int] = []

    for idx, (rel, data, mode) in enumerate(entries, start=1):
        full = "/" + rel
        parent, base = full.rsplit("/", 1)
        dirname = parent + "/"
        if dirname not in dir_to_idx:
            dir_to_idx[dirname] = len(dirnames)
            dirnames.append(dirname)
        dirindexes.append(dir_to_idx[dirname])
        basenames.append(base)
        filesizes.append(len(data))
        filemodes.append(stat.S_IFREG | mode)
        filerdevs.append(0)
        filemtimes.append(mtime)
        filedigests.append(sha256_bytes(data))
        filelinktos.append("")
        flags = 0
        if rel.startswith("usr/share/doc/"):
            flags = 1  # RPMFILE_DOC
        elif rel.startswith("usr/share/licenses/"):
            flags = 128  # RPMFILE_LICENSE
        elif rel.startswith("usr/share/man/"):
            flags = 1  # RPMFILE_DOC
        fileflags.append(flags)
        filelangs.append("")
        fileusers.append("root")
        filegroups.append("root")
        fileverify.append(0xFFFFFFFF)
        fileinodes.append(idx)
        filedevices.append(1)
        filecolors.append(2 if rel == "usr/bin/bliggity" else 0)
        fileclass.append(1 if rel == "usr/bin/bliggity" else 2)

    cpio_raw = build_newc_cpio(entries, mtime)
    payload = gzip_deterministic(cpio_raw)
    total_size = sum(filesizes)

    header_entries: list[tuple[int, int, object]] = [
        (100, RPM_STRING_ARRAY_TYPE, ["C"]),  # HEADERI18NTABLE
        (1000, RPM_STRING_TYPE, "bliggity"),  # NAME
        (1001, RPM_STRING_TYPE, version),  # VERSION
        (1002, RPM_STRING_TYPE, release),  # RELEASE
        (1004, RPM_I18NSTRING_TYPE, SUMMARY),  # SUMMARY
        (1005, RPM_I18NSTRING_TYPE, DESCRIPTION),  # DESCRIPTION
        (1006, RPM_INT32_TYPE, [mtime]),  # BUILDTIME
        (1009, RPM_INT32_TYPE, [total_size]),  # SIZE
        (1014, RPM_STRING_TYPE, LICENSE_SPDX),  # LICENSE
        (1015, RPM_STRING_TYPE, MAINTAINER),  # PACKAGER
        (1016, RPM_I18NSTRING_TYPE, "Development/Tools"),  # GROUP
        (1020, RPM_STRING_TYPE, URL),  # URL
        (1021, RPM_STRING_TYPE, "linux"),  # OS
        (1022, RPM_STRING_TYPE, "x86_64"),  # ARCH
        (1028, RPM_INT32_TYPE, filesizes),  # FILESIZES
        (1030, RPM_INT16_TYPE, filemodes),  # FILEMODES
        (1033, RPM_INT16_TYPE, filerdevs),  # FILERDEVS
        (1034, RPM_INT32_TYPE, filemtimes),  # FILEMTIMES
        (1035, RPM_STRING_ARRAY_TYPE, filedigests),  # FILEDIGESTS
        (1036, RPM_STRING_ARRAY_TYPE, filelinktos),  # FILELINKTOS
        (1037, RPM_INT32_TYPE, fileflags),  # FILEFLAGS
        (1039, RPM_STRING_ARRAY_TYPE, fileusers),  # FILEUSERNAME
        (1040, RPM_STRING_ARRAY_TYPE, filegroups),  # FILEGROUPNAME
        (1044, RPM_STRING_TYPE, f"bliggity-{version}-{release}.src.rpm"),  # SOURCERPM
        (1045, RPM_INT32_TYPE, fileverify),  # FILEVERIFYFLAGS
        (1047, RPM_STRING_ARRAY_TYPE, ["bliggity", "bliggity(x86-64)"]),  # PROVIDENAME
        (
            1048,
            RPM_INT32_TYPE,
            [
                0,
                RPMSENSE_RPMLIB | RPMSENSE_LESS | RPMSENSE_EQUAL,
                RPMSENSE_RPMLIB | RPMSENSE_LESS | RPMSENSE_EQUAL,
                RPMSENSE_RPMLIB | RPMSENSE_LESS | RPMSENSE_EQUAL,
            ],
        ),  # REQUIREFLAGS
        (
            1049,
            RPM_STRING_ARRAY_TYPE,
            [
                "git",
                "rpmlib(CompressedFileNames)",
                "rpmlib(FileDigests)",
                "rpmlib(PayloadFilesHavePrefix)",
            ],
        ),  # REQUIRENAME
        (1050, RPM_STRING_ARRAY_TYPE, ["", "3.0.4-1", "4.6.0-1", "4.0-1"]),  # REQUIREVERSION
        (1064, RPM_STRING_TYPE, "4.18.0"),  # RPMVERSION
        (1095, RPM_INT32_TYPE, filedevices),  # FILEDEVICES
        (1096, RPM_INT32_TYPE, fileinodes),  # FILEINODES
        (1097, RPM_STRING_ARRAY_TYPE, filelangs),  # FILELANGS
        (1112, RPM_INT32_TYPE, [RPMSENSE_EQUAL, RPMSENSE_EQUAL]),  # PROVIDEFLAGS
        (1113, RPM_STRING_ARRAY_TYPE, [f"{version}-{release}", f"{version}-{release}"]),  # PROVIDEVERSION
        (1116, RPM_INT32_TYPE, dirindexes),  # DIRINDEXES
        (1117, RPM_STRING_ARRAY_TYPE, basenames),  # BASENAMES
        (1118, RPM_STRING_ARRAY_TYPE, dirnames),  # DIRNAMES
        (1124, RPM_STRING_TYPE, "cpio"),  # PAYLOADFORMAT
        (1125, RPM_STRING_TYPE, "gzip"),  # PAYLOADCOMPRESSOR
        (1126, RPM_STRING_TYPE, "9"),  # PAYLOADFLAGS
        (1132, RPM_STRING_TYPE, "x86_64-linux"),  # PLATFORM
        (1140, RPM_INT32_TYPE, filecolors),  # FILECOLORS
        (1141, RPM_INT32_TYPE, fileclass),  # FILECLASS
        (1142, RPM_STRING_ARRAY_TYPE, ["", "ELF 64-bit LSB executable, x86-64, statically linked", "text"]),  # CLASSDICT
        (5011, RPM_INT32_TYPE, [8]),  # FILEDIGESTALGO (8 = SHA256)
        (5062, RPM_STRING_TYPE, "utf-8"),  # ENCODING
    ]
    main_header = build_rpm_header(63, header_entries)

    header_and_payload = main_header + payload
    sig_entries: list[tuple[int, int, object]] = [
        (269, RPM_STRING_TYPE, hashlib.sha1(main_header).hexdigest()),  # RPMSIGTAG_SHA1
        (273, RPM_STRING_TYPE, sha256_bytes(main_header)),  # RPMSIGTAG_SHA256
        (1000, RPM_INT32_TYPE, [len(header_and_payload)]),  # RPMSIGTAG_SIZE
        (1004, RPM_BIN_TYPE, hashlib.md5(header_and_payload).digest()),  # RPMSIGTAG_MD5
        (1007, RPM_INT32_TYPE, [len(cpio_raw)]),  # RPMSIGTAG_PAYLOADSIZE
    ]
    sig_header = build_rpm_header(62, sig_entries)
    sig_pad = b"\x00" * ((8 - (len(sig_header) % 8)) % 8)

    lead_name = f"bliggity-{version}-{release}.x86_64".encode("ascii")[:65]
    lead = struct.pack(
        ">4sBBHH66sHH16s",
        b"\xed\xab\xee\xdb",
        3,  # major
        0,  # minor
        0,  # type = binary
        1,  # archnum = x86_64
        lead_name,
        1,  # osnum = Linux
        5,  # signature_type = RPMSIGTYPE_HEADERSIG
        b"\x00" * 16,
    )
    assert len(lead) == 96

    out.write_bytes(lead + sig_header + sig_pad + header_and_payload)
    print(f"built rpm (pure-python RPM v4): {out} ({out.stat().st_size} bytes)")
    return out


def build_arch(root: Path, binary: Path, out_dir: Path, version: str, release: str) -> Path:
    if not shutil.which("makepkg"):
        print("skipping arch package: makepkg not found on PATH", file=sys.stderr)
        sys.exit(1)

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "arch"
        stage.mkdir(parents=True)
        copy_install(binary, stage / "bliggity", 0o755)
        copy_install(root / "packaging/man/bliggity.1", stage / "bliggity.1", 0o644)
        for f in DOC_FILES + LICENSE_FILES:
            copy_install(root / f, stage / f, 0o644)

        license_lines = "\n".join(
            f'  install -Dm644 "${{startdir}}/{f}" "${{pkgdir}}/usr/share/licenses/${{pkgname}}/{f}"'
            for f in LICENSE_FILES
        )
        doc_lines = "\n".join(
            f'  install -Dm644 "${{startdir}}/{f}" "${{pkgdir}}/usr/share/doc/${{pkgname}}/{f}"'
            for f in DOC_FILES
        )
        arch_pkgver = version.replace("-", "_")
        pkgbuild = f"""# Maintainer: {MAINTAINER}
pkgname=bliggity
pkgver={arch_pkgver}
pkgrel={release}
pkgdesc="{SUMMARY}, powered in-process by maria-rcks/bit and maria-rcks/bh"
arch=('x86_64')
url="{URL}"
license=('GPL-2.0-only' 'MIT' 'LGPL-2.1-or-later' 'Unicode-3.0')
depends=('git')
options=('!strip' '!debug')

package() {{
  install -Dm755 "${{startdir}}/bliggity" "${{pkgdir}}/usr/bin/bliggity"
  install -Dm644 "${{startdir}}/bliggity.1" "${{pkgdir}}/usr/share/man/man1/bliggity.1"
{doc_lines}
{license_lines}
}}
"""
        (stage / "PKGBUILD").write_text(pkgbuild, encoding="utf-8")
        env = os.environ.copy()
        env["PKGEXT"] = ".pkg.tar.zst"
        env["PKGDEST"] = str(out_dir.resolve())
        subprocess.run(["makepkg", "-f", "--nodeps"], cwd=stage, env=env, check=True)

    out = out_dir / f"bliggity-{arch_pkgver}-{release}-x86_64.pkg.tar.zst"
    if not out.exists():
        matches = sorted(out_dir.glob(f"bliggity-{arch_pkgver}-{release}-x86_64.pkg.tar.*"))
        if not matches:
            raise RuntimeError("makepkg did not produce a package archive")
        out = matches[0]
    print(f"built arch (native makepkg): {out} ({out.stat().st_size} bytes)")
    return out


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build bliggity Linux x86_64 packages.")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument("--bin", type=Path, default=None, help="Path to built static bliggity binary")
    p.add_argument("--out-dir", type=Path, default=None, help="Output directory (default: dist/packages)")
    p.add_argument("--version", default="0.2.0")
    p.add_argument("--release", default="1")
    p.add_argument(
        "--targets",
        default="tar,deb,rpm,arch",
        help="Comma-separated subset of: tar,deb,rpm,arch",
    )
    return p.parse_args()


SAFE_VER_RE = re.compile(r"^[0-9]+(?:\.[0-9]+)*(?:[-+.~][0-9A-Za-z.+~-]+)*$")


def validate_version(value: str, label: str) -> str:
    if not SAFE_VER_RE.fullmatch(value):
        raise SystemExit(f"error: invalid {label}: {value!r}")
    return value


def main() -> int:
    args = parse_args()
    args.version = validate_version(args.version, "version")
    args.release = validate_version(args.release, "release")
    root = args.root.resolve()
    binary = (args.bin or (root / "dist/bliggity")).resolve()
    if not binary.is_file():
        print(f"error: binary not found: {binary}", file=sys.stderr)
        return 1
    out_dir = (args.out_dir or (root / "dist/packages")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    mtime = int(os.environ.get("SOURCE_DATE_EPOCH", str(int(time.time()))))

    targets = [t.strip() for t in args.targets.split(",") if t.strip()]
    built: list[Path] = []
    for t in targets:
        if t == "tar":
            built.append(build_tarball(root, binary, out_dir, args.version, mtime))
        elif t == "deb":
            built.append(build_deb(root, binary, out_dir, args.version, args.release, mtime))
        elif t == "rpm":
            built.append(build_rpm(root, binary, out_dir, args.version, args.release, mtime))
        elif t == "arch":
            built.append(build_arch(root, binary, out_dir, args.version, args.release))
        else:
            print(f"error: unknown target '{t}'", file=sys.stderr)
            return 2

    sums_path = out_dir / "SHA256SUMS.txt"
    all_artifacts = sorted(
        p for p in out_dir.iterdir()
        if p.is_file() and p.name != "SHA256SUMS.txt"
    )
    sums_lines = [f"{sha256_file(p)}  {p.name}\n" for p in all_artifacts]
    sums_path.write_text("".join(sums_lines), encoding="utf-8")
    print(f"wrote checksums: {sums_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
