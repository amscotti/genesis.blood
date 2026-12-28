#!/usr/bin/env python3
"""Fetch and SHA-256-verify every suite and test ROM listed in the manifest."""

from __future__ import annotations

import hashlib
import os
import platform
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


def extract_tar(archive: Path, dest: Path, mode: str = "r:gz") -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, mode) as tf:
        tf.extractall(dest, filter="data")


def ensure_archive(url: str, sha: str, name: str) -> Path:
    path = CACHE / name
    if not path.exists() or sha256_file(path) != sha:
        print(f"fetch: downloading {url}")
        download(url, path)
    actual = sha256_file(path)
    if actual != sha:
        raise SystemExit(f"fetch: {name} SHA-256 {actual} != {sha}")
    return path


def host_arch() -> str:
    machine = platform.machine().lower()
    if machine in {"x86_64", "amd64"}:
        return "x86_64"
    if machine in {"aarch64", "arm64"}:
        return "aarch64"
    raise SystemExit(f"fetch: no pinned m68k-elf toolchain for host architecture {machine}")


def ensure_m68k_toolchain(source: dict[str, str]) -> Path:
    if platform.system() == "Darwin":
        gcc = shutil.which("m68k-elf-gcc")
        if gcc:
            print(f"fetch: using system m68k-elf-gcc at {gcc}")
            return Path(gcc).parent
        raise SystemExit(
            "fetch: av-test-roms need a Linux m68k-elf toolchain (pinned archives are Linux-only) "
            "or m68k-elf-gcc on PATH; none found on this macOS host"
        )
    arch = host_arch()
    archive_name = source[f"linux_{arch}_archive"]
    archive_sha = source[f"linux_{arch}_sha256"]
    url = source["url"].rstrip("/") + "/" + archive_name
    archive = ensure_archive(url, archive_sha, archive_name)
    version = source["version"]
    root = CACHE / f"m68k-elf-{version}-{arch}"
    gcc = root / "bin" / "m68k-elf-gcc"
    objcopy = root / "bin" / "m68k-elf-objcopy"
    if not gcc.is_file() or not objcopy.is_file():
        if root.exists():
            shutil.rmtree(root)
        extract_dir = CACHE / f"m68k-elf-extract-{arch}"
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        print(f"fetch: extracting {archive_name}")
        extract_tar(archive, extract_dir, "r:xz")
        children = [path for path in extract_dir.iterdir() if path.is_dir()]
        if len(children) != 1:
            raise SystemExit(f"fetch: unexpected layout in {archive_name}")
        children[0].rename(root)
        shutil.rmtree(extract_dir)
    if not gcc.is_file() or not objcopy.is_file():
        raise SystemExit(f"fetch: pinned toolchain is missing m68k-elf-gcc under {root}")
    print(f"fetch: using pinned m68k-elf toolchain {version} ({arch})")
    return root / "bin"


def build_av_test_roms(src_root: Path, dest: Path, toolchain: dict[str, str]) -> dict[str, str]:
    built: dict[str, str] = {}
    dest.mkdir(parents=True, exist_ok=True)
    bin_dir = ensure_m68k_toolchain(toolchain)
    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
    md = src_root / "targets" / "md"
    # The pinned binutils .incbin search needs the generated data directory on the assembler path.
    asflags = "-m68000 -x assembler-with-cpp -I ../../build/md/gen -Wa,-I../../build/md/gen"
    subprocess.run(["make", "-C", str(md), "clean"], check=False, env=env)
    subprocess.run(["make", "-C", str(md), f"ASFLAGS={asflags}"], check=True, env=env)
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
    built = build_av_test_roms(extract_dir, dest, sources["m68k_elf"])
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
                f"fetch: {case['file']} is missing and could not be built with the pinned m68k-elf toolchain"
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
