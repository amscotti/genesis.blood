#!/usr/bin/env python3
"""Write 3x-upscaled side-by-side comparison PNGs for Phase 6."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tomllib
from pathlib import Path

from audio_roms import write_roms
from oracle_run import CORE, ORACLE, ROOT, run_oracle
from pngutil import pixel_diff, render_side_by_side, write_png

MANIFEST = ROOT / "conformance" / "manifest.toml"
PHASE = 6
OUT = ROOT / "conformance" / "reports" / "screenshots" / f"phase-{PHASE}"
GENESIS = ROOT / "build" / "genesis"


def rom_cases(manifest: dict) -> list[dict]:
    cases = []
    for item in manifest["md_test"] + manifest["av_test_roms"]:
        folder = "md_test" if item in manifest["md_test"] else "av_test_roms"
        cases.append(
            {
                "id": item["id"],
                "path": ROOT / "conformance" / "roms" / folder / item["file"],
                "region": item["region"],
                "checkpoint_frame": item["checkpoint_frame"],
                "frames": item["frames"],
                "press": item.get("press"),
                "press2": item.get("press2"),
                "pad": item.get("pad"),
            }
        )
    roms = write_roms(ROOT / "conformance" / "reports" / "work" / "audio-roms")
    for item in manifest["audio_rom"]:
        cases.append(
            {
                "id": item["id"],
                "path": roms[item["kind"]],
                "region": item["region"],
                "checkpoint_frame": item["checkpoint_frame"],
                "frames": item["frames"],
                "press": None,
                "press2": None,
                "pad": None,
            }
        )
    return cases


def safe_name(case_id: str) -> str:
    return case_id.replace("/", "_").replace("^", "_").replace("!", "").replace("(", "").replace(")", "")


def genesis_cmd(case: dict, rgb_path: Path) -> list[str]:
    cmd = [
        str(GENESIS),
        "--headless",
        "--region",
        case["region"],
        "--frames",
        str(case["frames"]),
        "--checkpoint",
        str(case["checkpoint_frame"]),
        "--rgb",
        str(rgb_path),
    ]
    if case.get("press"):
        cmd.extend(["--press", str(case["press"])])
    if case.get("press2"):
        cmd.extend(["--press2", str(case["press2"])])
    if case.get("pad"):
        cmd.extend(["--pad", str(case["pad"])])
    cmd.append(str(case["path"]))
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["genesis", "oracle"], default="genesis")
    args = parser.parse_args()
    if not ORACLE.exists() or not CORE.exists():
        raise SystemExit("screenshots: oracle is not built")
    manifest = tomllib.loads(MANIFEST.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    for case in rom_cases(manifest):
        work = ROOT / "conformance" / "reports" / "work" / "screenshots" / case["id"]
        oracle_a = run_oracle(
            case["path"],
            case["region"],
            case["frames"],
            case["checkpoint_frame"],
            work / "oracle-a",
            case.get("press"),
            case.get("pad"),
            case.get("press2"),
        )
        width = oracle_a["width"]
        height = oracle_a["height"]
        if args.engine == "oracle":
            oracle_b = run_oracle(
                case["path"],
                case["region"],
                case["frames"],
                case["checkpoint_frame"],
                work / "oracle-b",
                case.get("press"),
                case.get("pad"),
                case.get("press2"),
            )
            left = oracle_a["rgb"]
            right = oracle_b["rgb"]
            left_label = "oracle A"
            right_label = "oracle B"
            suffix = "oracle-self"
        else:
            rgb_path = work / "genesis.rgb"
            proc = subprocess.run(
                genesis_cmd(case, rgb_path),
                check=False,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0 or not rgb_path.exists():
                raise SystemExit(f"screenshots: genesis failed for {case['id']}: {(proc.stderr or proc.stdout).strip()}")
            left = rgb_path.read_bytes()
            if len(left) != width * height * 3:
                raise SystemExit(f"screenshots: genesis framebuffer size mismatch for {case['id']}")
            right = oracle_a["rgb"]
            left_label = "genesis.blood"
            right_label = "Genesis Plus GX"
            suffix = "vs-oracle"
        diff = pixel_diff(left, right)
        total = width * height
        banner = (
            f"{case['id']} frame {case['checkpoint_frame']} "
            f"{width}x{height} diff {diff}/{total}"
        )
        out_w, out_h, rgb = render_side_by_side(
            left, right, width, height, banner, left_label, right_label, scale=3
        )
        path = OUT / f"{safe_name(case['id'])}-{suffix}.png"
        write_png(path, out_w, out_h, rgb)
        written.append(path)
        print(f"screenshots: wrote {path} pixel-diff={diff}/{total}")
    if not written:
        raise SystemExit("screenshots: no comparison images were written")
    print(f"screenshots: {len(written)} PNGs under {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
