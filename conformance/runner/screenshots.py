#!/usr/bin/env python3
"""Write 3x-upscaled side-by-side comparison PNGs for Phase 7."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tomllib
from pathlib import Path

from audio_roms import write_roms
from conform import expected_sdl_window
from mcp_client import mcp_capture_rgb
from oracle_run import CORE, ORACLE, ROOT, run_oracle
from pngutil import pixel_diff, render_side_by_side, scale_nn, write_png

MANIFEST = ROOT / "conformance" / "manifest.toml"
PHASE = 7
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


def write_compare(path: Path, left: bytes, right: bytes, width: int, height: int, banner: str, left_label: str, right_label: str) -> int:
    diff = pixel_diff(left, right)
    total = width * height
    out_w, out_h, rgb = render_side_by_side(
        left, right, width, height, f"{banner} diff {diff}/{total}", left_label, right_label, scale=3
    )
    write_png(path, out_w, out_h, rgb)
    print(f"screenshots: wrote {path} pixel-diff={diff}/{total}")
    return diff


def write_scaled(path: Path, rgb: bytes, width: int, height: int, scale: int = 3) -> None:
    out_w, out_h, scaled = scale_nn(rgb, width, height, scale)
    write_png(path, out_w, out_h, scaled)
    print(f"screenshots: wrote {path}")


def sdl_env() -> dict[str, str]:
    env = os.environ.copy()
    if sys.platform.startswith("linux"):
        env.setdefault("DISPLAY", ":1")
        env.setdefault("SDL_VIDEODRIVER", "x11")
    env.setdefault("SDL_AUDIODRIVER", "dummy")
    lib = str(ROOT / "third_party" / "sdl3" / "lib")
    env["LD_LIBRARY_PATH"] = lib + ((":" + env["LD_LIBRARY_PATH"]) if env.get("LD_LIBRARY_PATH") else "")
    return env


def capture_sdl(case: dict, work: Path) -> tuple[bytes, bytes, int, int, int, int]:
    work.mkdir(parents=True, exist_ok=True)
    present = work / "present.rgb"
    window = work / "window.rgb"
    present.unlink(missing_ok=True)
    window.unlink(missing_ok=True)
    cmd = [
        str(GENESIS),
        "--sdl-verify",
        str(case["checkpoint_frame"]),
        "--present",
        str(present),
        "--window",
        str(window),
        "--region",
        case["region"],
    ]
    if case.get("press"):
        cmd.extend(["--press", str(case["press"])])
    if case.get("press2"):
        cmd.extend(["--press2", str(case["press2"])])
    if case.get("pad"):
        cmd.extend(["--pad", str(case["pad"])])
    cmd.append(str(case["path"]))
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True, env=sdl_env())
    if proc.returncode != 0 or not present.exists() or not window.exists():
        raise SystemExit(f"screenshots: SDL verify failed for {case['id']}: {(proc.stderr or proc.stdout).strip()}")
    meta = {}
    for line in proc.stdout.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            meta[key] = value
    width = int(meta["width"])
    height = int(meta["height"])
    win_w = int(meta["window_width"])
    win_h = int(meta["window_height"])
    present_rgb = present.read_bytes()
    window_rgb = window.read_bytes()
    if len(present_rgb) != width * height * 3:
        raise SystemExit(f"screenshots: SDL present size mismatch for {case['id']}")
    if len(window_rgb) != win_w * win_h * 3:
        raise SystemExit(f"screenshots: SDL window size mismatch for {case['id']}")
    if sum(window_rgb) == 0:
        raise SystemExit(f"screenshots: SDL window capture is blank for {case['id']}")
    return present_rgb, window_rgb, width, height, win_w, win_h


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["genesis", "oracle"], default="genesis")
    args = parser.parse_args()
    if not ORACLE.exists() or not CORE.exists():
        raise SystemExit("screenshots: oracle is not built")
    manifest = tomllib.loads(MANIFEST.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in OUT.glob("*.png"):
        if stale.name.endswith(("-vs-oracle.png", "-oracle-self.png", "-mcp-vs-oracle.png", "-sdl-present-vs-oracle.png", "-sdl-window.png")):
            stale.unlink(missing_ok=True)
    written = []
    max_diff = 0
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
            rgb_path.unlink(missing_ok=True)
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
        banner = f"{case['id']} frame {case['checkpoint_frame']} {width}x{height}"
        path = OUT / f"{safe_name(case['id'])}-{suffix}.png"
        max_diff = max(max_diff, write_compare(path, left, right, width, height, banner, left_label, right_label))
        written.append(path)
        if args.engine == "genesis" and case["id"] not in {"fm_tone", "dac_pcm", "psg_tone"}:
            mcp_w, mcp_h, mcp_rgb, _png = mcp_capture_rgb(case)
            if mcp_w != width or mcp_h != height:
                raise SystemExit(f"screenshots: MCP screenshot size mismatch for {case['id']}")
            mcp_path = OUT / f"{safe_name(case['id'])}-mcp-vs-oracle.png"
            max_diff = max(max_diff, write_compare(
                mcp_path,
                mcp_rgb,
                oracle_a["rgb"],
                width,
                height,
                f"{case['id']} MCP frame {case['checkpoint_frame']} {width}x{height}",
                "MCP genesis_screenshot",
                "Genesis Plus GX",
            ))
            written.append(mcp_path)
            present_rgb, window_rgb, sdl_w, sdl_h, win_w, win_h = capture_sdl(case, work / "sdl")
            if sdl_w != width or sdl_h != height:
                raise SystemExit(f"screenshots: SDL present size mismatch for {case['id']}")
            window_diff = pixel_diff(window_rgb, expected_sdl_window(oracle_a["rgb"], width, height, win_w, win_h))
            if window_diff != 0:
                raise SystemExit(f"screenshots: SDL window scaled picture differs for {case['id']} ({window_diff}/{win_w * win_h})")
            sdl_path = OUT / f"{safe_name(case['id'])}-sdl-present-vs-oracle.png"
            max_diff = max(max_diff, write_compare(
                sdl_path,
                present_rgb,
                oracle_a["rgb"],
                width,
                height,
                f"{case['id']} SDL3 present frame {case['checkpoint_frame']} {width}x{height}",
                "SDL3 present",
                "Genesis Plus GX",
            ))
            written.append(sdl_path)
            window_path = OUT / f"{safe_name(case['id'])}-sdl-window.png"
            write_scaled(window_path, window_rgb, win_w, win_h, scale=1)
            written.append(window_path)
    if not written:
        raise SystemExit("screenshots: no comparison images were written")
    print(f"screenshots: {len(written)} PNGs under {OUT}")
    if max_diff != 0:
        print(f"screenshots: pixel differences found (max {max_diff})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
