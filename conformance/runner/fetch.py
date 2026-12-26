#!/usr/bin/env python3
"""Fetch and SHA-256-verify every suite and test ROM listed in the manifest."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "conformance" / "manifest.toml"
ROMS = ROOT / "conformance" / "roms"
CACHE = ROOT / "conformance" / "cache"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(dest)


def extract_tar(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:gz") as tf:
        tf.extractall(dest)


def ensure_archive(url: str, sha: str, name: str) -> Path:
    path = CACHE / name
    if not path.exists() or sha256_file(path) != sha:
        print(f"fetch: downloading {url}")
        download(url, path)
    actual = sha256_file(path)
    if actual != sha:
        raise SystemExit(f"fetch: {name} SHA-256 {actual} != {sha}")
    return path


def find_m68k_toolchain() -> dict[str, str] | None:
    prefixes = []
    if shutil.which("m68k-elf-gcc") and shutil.which("m68k-elf-objcopy"):
        prefixes.append("m68k-elf-")
    if shutil.which("m68k-linux-gnu-gcc") and shutil.which("m68k-linux-gnu-objcopy"):
        prefixes.append("m68k-linux-gnu-")
    if not prefixes:
        return None
    prefix = prefixes[0]
    wrap = CACHE / "m68k-elf-bin"
    wrap.mkdir(parents=True, exist_ok=True)
    mapping = {
        "gcc": f"{prefix}gcc",
        "objcopy": f"{prefix}objcopy",
        "as": f"{prefix}as",
        "ld": f"{prefix}ld",
    }
    for tool, real in mapping.items():
        target = wrap / f"m68k-elf-{tool}"
        real_path = shutil.which(real)
        if real_path is None:
            continue
        if target.exists() or target.is_symlink():
            target.unlink()
        target.symlink_to(real_path)
    return {"PATH": f"{wrap}:{os.environ.get('PATH', '')}"}


def build_av_test_roms(src_root: Path, dest: Path) -> dict[str, str]:
    env_extra = find_m68k_toolchain()
    built: dict[str, str] = {}
    dest.mkdir(parents=True, exist_ok=True)
    if env_extra is None:
        print("fetch: m68k compiler not available; cannot build av-test-roms from source")
        return built
    env = os.environ.copy()
    env.update(env_extra)
    md = src_root / "targets" / "md"
    subprocess.run(["make", "-C", str(md), "clean"], check=False, env=env)
    subprocess.run(["make", "-C", str(md)], check=True, env=env)
    dist = src_root / "dist" / "md"
    for name in ("testcard.bin", "inputtest.bin", "overscan.bin"):
        src = dist / name
        if not src.exists():
            raise SystemExit(f"fetch: av-test-roms build did not produce {name}")
        out = dest / name
        shutil.copy2(src, out)
        built[name] = sha256_file(out)
        print(f"fetch: built {name} sha256={built[name]}")
    return built


def verify_path(path: Path, expected: str, label: str) -> None:
    if not path.exists():
        raise SystemExit(f"fetch: missing {label} at {path}")
    actual = sha256_file(path)
    if actual != expected:
        raise SystemExit(f"fetch: {label} SHA-256 {actual} != {expected}")


def main() -> int:
    manifest = tomllib.loads(MANIFEST.read_text())
    ROMS.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)

    sources = manifest["sources"]

    m68k = sources["m68000"]
    archive = ensure_archive(m68k["archive_url"], m68k["archive_sha256"], "m68000.tar.gz")
    extract_dir = CACHE / "m68000-src"
    if not (extract_dir / "v1").exists():
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        extract_tar(archive, CACHE / "m68000-extract")
        extracted = next((CACHE / "m68000-extract").iterdir())
        extracted.rename(extract_dir)
    dest = ROMS / "m68000"
    dest.mkdir(parents=True, exist_ok=True)
    for case in manifest["m68000"]:
        src = extract_dir / "v1" / case["file"]
        out = dest / case["file"]
        if not out.exists():
            shutil.copy2(src, out)
        verify_path(out, case["sha256"], case["file"])

    z80 = sources["z80"]
    archive = ensure_archive(z80["archive_url"], z80["archive_sha256"], "z80.tar.gz")
    extract_dir = CACHE / "z80-src"
    if not (extract_dir / "v1").exists():
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        extract_tar(archive, CACHE / "z80-extract")
        extracted = next((CACHE / "z80-extract").iterdir())
        extracted.rename(extract_dir)
    dest = ROMS / "z80"
    dest.mkdir(parents=True, exist_ok=True)
    for case in manifest["z80"]:
        src = extract_dir / "v1" / case["file"]
        out = dest / case["file"]
        if not out.exists():
            shutil.copy2(src, out)
        verify_path(out, case["sha256"], case["file"])

    zex = sources["zexall"]
    archive = ensure_archive(zex["archive_url"], zex["archive_sha256"], "zexall.tar.gz")
    extract_dir = CACHE / "zexall-src"
    if not extract_dir.exists():
        extract_tar(archive, CACHE / "zexall-extract")
        extracted = next((CACHE / "zexall-extract").iterdir())
        extracted.rename(extract_dir)
    dest = ROMS / "zexall"
    dest.mkdir(parents=True, exist_ok=True)
    for case in manifest["zexall"]:
        matches = list(extract_dir.rglob(case["file"]))
        if not matches:
            raise SystemExit(f"fetch: {case['file']} not in ZEXALL archive")
        out = dest / case["file"]
        if not out.exists():
            shutil.copy2(matches[0], out)
        verify_path(out, case["sha256"], case["file"])

    md = sources["md_test"]
    dest = ROMS / "md_test"
    dest.mkdir(parents=True, exist_ok=True)
    for case in manifest["md_test"]:
        out = dest / case["file"]
        if not out.exists():
            print(f"fetch: downloading {case['file']}")
            download(case["url"], out)
        verify_path(out, case["sha256"], case["file"])

    av = sources["av_test_roms"]
    archive = ensure_archive(av["archive_url"], av["archive_sha256"], "av-test-roms.tar.gz")
    extract_dir = CACHE / "av-test-roms-src"
    if not extract_dir.exists():
        extract_tar(archive, CACHE / "av-extract")
        extracted = next((CACHE / "av-extract").iterdir())
        extracted.rename(extract_dir)
    dest = ROMS / "av_test_roms"
    dest.mkdir(parents=True, exist_ok=True)
    built = build_av_test_roms(extract_dir, dest)
    checksum_log = ROOT / "conformance" / "reports" / "av-test-roms-checksums.txt"
    checksum_log.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for case in manifest["av_test_roms"]:
        out = dest / case["file"]
        expected = case.get("sha256") or ""
        if expected:
            verify_path(out, expected, case["file"])
        elif out.exists():
            actual = sha256_file(out)
            print(f"fetch: recorded built checksum {case['file']} {actual}")
        else:
            raise SystemExit(
                f"fetch: {case['file']} is missing and could not be built; install m68k-elf-gcc"
            )
        if out.exists():
            lines.append(f"{sha256_file(out)}  {case['file']}")
    checksum_log.write_text("\n".join(lines) + ("\n" if lines else ""))
    if built:
        print("fetch: av-test-roms built from source")

    print("fetch: all manifest files verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
