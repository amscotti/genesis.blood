#!/usr/bin/env python3
"""Generate conformance/manifest.toml from fetched, verified suite files."""

from __future__ import annotations

import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path("/tmp/phase0-dl")
OUT = ROOT / "conformance" / "manifest.toml"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tar_members(archive: Path, suffix: str) -> list[tuple[str, str]]:
    items = []
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            name = Path(member.name).name
            if "/v1/" in member.name.replace("\\", "/") and name.endswith(suffix):
                data = tf.extractfile(member).read()
                items.append((name, sha256_bytes(data)))
    items.sort()
    return items


def toml_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def main() -> None:
    m68k_archive = CACHE / "m68000.tar.gz"
    z80_archive = CACHE / "z80.tar.gz"
    m68k_files = tar_members(m68k_archive, ".json.bin")
    z80_files = tar_members(z80_archive, ".json")
    if len(m68k_files) != 127:
        raise SystemExit(f"expected 127 m68000 files, got {len(m68k_files)}")
    if len(z80_files) != 1604:
        raise SystemExit(f"expected 1604 z80 files, got {len(z80_files)}")

    md_roms = [
        ("vdpfifotesting", "nemesis^vdpfifotesting.md", "8b0ed3944893d679cdb625d6c6fee57f6e07cb117136cc1c212bcc9793bcfefa"),
        ("spritemaskingtestrom", "nemesis^spritemaskingtestrom.md", "1331819ef3ed07c6a4512a8970a4d3488f2c0af6daaf382e2b6c0b0b29dc967d"),
        ("dma_speed_test_v2", "(!)ti_^dma_speed_test_v2.md", "22aad6858c06af91a0181f9b245b38506e5aa4092ec98220bb6bdd7101dd3337"),
        ("misc_test_v2", "(!)ti_^misc_test_v2.md", "d1c9971b31425ca8257b0431f4d88556ce4fd391fb648a6feb2f6c99f38283b4"),
        ("test_cpu_speed_v10", "(!)ti_^test_cpu_speed_v10.md", "6c896e0f1b52ce1517fb337ccc2e5bdfef8b33e1e64895f7a1770185e222875b"),
        ("test_inst_speed", "(!)ti_^test_inst_speed.md", "3669265c468671d04607440459fbc7600be46b6e5b0fd63ac3a74c8b61fa54fa"),
        ("softchecker", "papi^softchecker.md", "aaa841179cf4978bdcb79c7bae0a10790659f2b47f12693111e79cc89bbbfe79"),
    ]

    av_checksums = {}
    av_dir = ROOT / "conformance" / "roms" / "av_test_roms"
    for name in ("testcard.bin", "inputtest.bin", "overscan.bin"):
        path = av_dir / name
        if path.exists():
            av_checksums[name] = sha256_file(path)

    lines = [
        "# Pinned conformance inputs for genesis.blood.",
        "# Suites and unredistributed ROMs are fetched into conformance/roms/ and never committed.",
        "",
        "[sources.m68000]",
        'name = "SingleStepTests/m68000"',
        'url = "https://github.com/SingleStepTests/m68000"',
        'commit = "64b253116a3de04aaac4346c43680960dc9b67e5"',
        'archive_url = "https://github.com/SingleStepTests/m68000/archive/64b253116a3de04aaac4346c43680960dc9b67e5.tar.gz"',
        f'archive_sha256 = "{sha256_file(m68k_archive)}"',
        'license = "MIT"',
        "",
        "[sources.z80]",
        'name = "SingleStepTests/z80"',
        'url = "https://github.com/SingleStepTests/z80"',
        'commit = "ebe1875d48f374bcfd4b505d8eb8ee751568b5f7"',
        'archive_url = "https://github.com/SingleStepTests/z80/archive/ebe1875d48f374bcfd4b505d8eb8ee751568b5f7.tar.gz"',
        f'archive_sha256 = "{sha256_file(z80_archive)}"',
        'license = "MIT"',
        "",
        "[sources.zexall]",
        'name = "ZEXDOC & ZEXALL"',
        'url = "https://github.com/agn453/ZEXALL"',
        'commit = "8f71d418bae69a476a5a0e5c6e122c8801b8d9f4"',
        'archive_url = "https://github.com/agn453/ZEXALL/archive/8f71d418bae69a476a5a0e5c6e122c8801b8d9f4.tar.gz"',
        'archive_sha256 = "8a38d9885d343d4191af9609c9ccb31ae1a85e569e4c1918dabc778d3c005d07"',
        'license = "GPL-2.0"',
        "",
        "[sources.md_test]",
        'name = "Mega Drive Hardware Test ROMs"',
        'url = "https://github.com/FitzRoyX/emulator-test-roms"',
        'commit = "79a81af8084217c9c311e647faffc58a8d4e68d1"',
        'license = "unspecified; fetch and verify; do not commit"',
        "",
        "[sources.av_test_roms]",
        'name = "av-test-roms Mega Drive Suite"',
        'url = "https://github.com/stoatworks-labs/av-test-roms"',
        'commit = "42de55f7a251ee9fcc04759cf9effa747c79f65f"',
        'archive_url = "https://github.com/stoatworks-labs/av-test-roms/archive/42de55f7a251ee9fcc04759cf9effa747c79f65f.tar.gz"',
        'archive_sha256 = "4d827506a3b1f895d102a57bf9747e1e62f456ca83fc39ae3224675ed8846d9e"',
        'license = "MIT"',
        "",
        "# Pinned m68k-elf GCC used to build av-test-roms on a machine with no cross compiler.",
        "# Archive hashes match https://newos.org/toolchains/SHA256SUMS.",
        "[sources.m68k_elf]",
        'name = "m68k-elf GCC 15.2.0"',
        'url = "https://newos.org/toolchains/"',
        'version = "15.2.0"',
        'linux_x86_64_archive = "m68k-elf-15.2.0-Linux-x86_64.tar.xz"',
        'linux_x86_64_sha256 = "9ab284834522f4250b4554cde2916269dc27f21fd6139bee19ee773c5051ed07"',
        'linux_aarch64_archive = "m68k-elf-15.2.0-Linux-aarch64.tar.xz"',
        'linux_aarch64_sha256 = "7ec135dd99bd5e09a7e015f00ace35143c427306fc58926f0cb77b504bc39bcb"',
        'license = "GPL-3.0-or-later"',
        "",
    ]

    for name, digest in m68k_files:
        exception = name in {"TAS.json.bin", "TRAPV.json.bin"}
        lines.extend(
            [
                "[[m68000]]",
                f'file = "{name}"',
                'source = "SingleStepTests/m68000"',
                'region = "n/a"',
                'tier = "cpu-m68000"',
                'protocol = "registers-ram-cycles"',
                "checkpoint_frame = 0",
                f'sha256 = "{digest}"',
                f"exception = {'true' if exception else 'false'}",
                "",
            ]
        )

    for name, digest in z80_files:
        lines.extend(
            [
                "[[z80]]",
                f'file = "{name}"',
                'source = "SingleStepTests/z80"',
                'region = "n/a"',
                'tier = "cpu-z80"',
                'protocol = "registers-ram-cycles"',
                "checkpoint_frame = 0",
                f'sha256 = "{digest}"',
                "",
            ]
        )

    zex_files = [
        ("zexdoc.com", "34923a7ed82285d3038b2d54bd64899e12173eebb61f9d07b4fc72e78af2ae8f"),
        ("zexall.com", "6e2da55147a04f28d303d5da6a1e6b771557ac244653590a0f24a2d39c8537e8"),
    ]
    for name, digest in zex_files:
        lines.extend(
            [
                "[[zexall]]",
                f'file = "{name}"',
                'source = "ZEXALL"',
                'region = "n/a"',
                'tier = "cpu-zex"',
                'protocol = "bdos-ok"',
                "checkpoint_frame = 0",
                f'sha256 = "{digest}"',
                "",
            ]
        )

    commit = "79a81af8084217c9c311e647faffc58a8d4e68d1"
    for case_id, filename, digest in md_roms:
        url = (
            "https://raw.githubusercontent.com/FitzRoyX/emulator-test-roms/"
            f"{commit}/md_test/{urllib_quote(filename)}"
        )
        lines.extend(
            [
                "[[md_test]]",
                f'id = "{case_id}"',
                f'file = "{toml_escape(filename)}"',
                f'url = "{url}"',
                'source = "md_test"',
                'region = "ntsc-u"',
                'tier = "hw-rom"',
                'protocol = "framebuffer-oracle"',
                "checkpoint_frame = 180",
                "frames = 180",
                f'sha256 = "{digest}"',
                "",
            ]
        )

    av_cases = [
        ("testcard", "testcard.bin", None, None),
        ("inputtest", "inputtest.bin", "1:2", "3"),
        ("inputtest_3b_combo", "inputtest.bin", "1:267", "3"),
        ("inputtest_6b_xyz", "inputtest.bin", "1:3588", "6"),
        ("inputtest_6b_all", "inputtest.bin", "1:4095", "6"),
        ("overscan", "overscan.bin", None, None),
    ]
    for case_id, filename, press, pad in av_cases:
        digest = av_checksums.get(filename, "")
        lines.extend(
            [
                "[[av_test_roms]]",
                f'id = "{case_id}"',
                f'file = "{filename}"',
                'source = "av-test-roms"',
                'region = "ntsc-u"',
                'tier = "av-rom"',
                'protocol = "framebuffer-oracle"',
                "checkpoint_frame = 60",
                "frames = 60",
                f'sha256 = "{digest}"',
            ]
        )
        if press:
            lines.append(f'press = "{press}"')
        if pad:
            lines.append(f'pad = "{pad}"')
        lines.append("")

    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT} m68000={len(m68k_files)} z80={len(z80_files)}")


def urllib_quote(name: str) -> str:
    from urllib.parse import quote

    return quote(name, safe="")


if __name__ == "__main__":
    main()
