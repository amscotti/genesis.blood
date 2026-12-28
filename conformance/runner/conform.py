#!/usr/bin/env python3
"""Tiered conformance runner and Phase 7 scoreboard writer."""

from __future__ import annotations

import argparse
import json
import math
import struct
import subprocess
import sys
import tomllib
import wave
from pathlib import Path

from audio_roms import write_roms
from mcp_client import mcp_capture_rgb
from oracle_run import CORE, ORACLE, ROOT, run_oracle, sha256_file
from pngutil import pixel_diff

MANIFEST = ROOT / "conformance" / "manifest.toml"
REPORTS = ROOT / "conformance" / "reports"
GENESIS = ROOT / "build" / "genesis"
PHASE = 7
PHASE4_ROMS = {
    "vdpfifotesting",
    "spritemaskingtestrom",
    "dma_speed_test_v2",
    "misc_test_v2",
    "test_cpu_speed_v10",
    "test_inst_speed",
    "softchecker",
    "testcard",
    "overscan",
}


def load_manifest() -> dict:
    return tomllib.loads(MANIFEST.read_text())


def audio_cases(manifest: dict) -> list[dict]:
    audio = manifest["audio"]
    roms = write_roms(REPORTS / "work" / "audio-roms")
    cases = []
    for item in manifest["audio_rom"]:
        cases.append(
            {
                "id": item["id"],
                "kind": "audio",
                "path": roms[item["kind"]],
                "region": item["region"],
                "tier": item["tier"],
                "protocol": item["protocol"],
                "checkpoint_frame": item["checkpoint_frame"],
                "frames": item["frames"],
                "correlation_min": audio["correlation_min"],
                "rms_max": audio["rms_max"],
                "lag_max": audio["lag_max"],
                "silence_peak_max": audio["silence_peak_max"],
                "oracle_active_peak_min": audio["oracle_active_peak_min"],
            }
        )
    return cases


def read_wav_channels(path: Path) -> tuple[list[int], list[int]]:
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        raw = wav.readframes(frames)
        samples = struct.unpack("<" + "h" * (frames * 2), raw)
    return list(samples[0::2]), list(samples[1::2])


def channel_metrics(ours: list[int], oracle: list[int]) -> tuple[float, float]:
    n = min(len(ours), len(oracle))
    if n == 0:
        return 0.0, 0.0
    a = ours[:n]
    b = oracle[:n]
    mean_a = sum(a) / n
    mean_b = sum(b) / n
    num = sum((x - mean_a) * (y - mean_b) for x, y in zip(a, b))
    den_a = math.sqrt(sum((x - mean_a) ** 2 for x in a))
    den_b = math.sqrt(sum((y - mean_b) ** 2 for y in b))
    corr = 0.0 if den_a == 0.0 or den_b == 0.0 else num / (den_a * den_b)
    rms = math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / n)
    return corr, rms


def best_lag_metrics(ours: list[int], oracle: list[int], lag_max: int) -> tuple[float, float, int]:
    best = (-2.0, 0.0, 0)
    for lag in range(-lag_max, lag_max + 1):
        if lag >= 0:
            left = ours[lag:]
            right = oracle[: max(0, len(ours) - lag)]
        else:
            left = ours[: len(ours) + lag]
            right = oracle[-lag:]
        corr, rms = channel_metrics(left, right)
        if corr > best[0]:
            best = (corr, rms, lag)
    return best


def compare_audio(ours_wav: Path, oracle_wav: Path, case: dict) -> dict:
    ours_l, ours_r = read_wav_channels(ours_wav)
    oracle_l, oracle_r = read_wav_channels(oracle_wav)
    wav_ok = True
    for wav_path in (ours_wav, oracle_wav):
        with wave.open(str(wav_path), "rb") as wav:
            if wav.getframerate() != 44100 or wav.getnchannels() != 2 or wav.getsampwidth() != 2:
                wav_ok = False
    left = best_lag_metrics(ours_l, oracle_l, case["lag_max"])
    right = best_lag_metrics(ours_r, oracle_r, case["lag_max"])
    corr = min(left[0], right[0])
    rms = max(left[1], right[1])
    lag = left[2] if left[0] <= right[0] else right[2]
    ours_peak = max((abs(v) for v in ours_l + ours_r), default=0)
    oracle_peak = max((abs(v) for v in oracle_l + oracle_r), default=0)
    silent = ours_peak <= case["silence_peak_max"] and oracle_peak >= case["oracle_active_peak_min"]
    lengths_equal = abs(len(ours_l) - len(oracle_l)) <= 2 and abs(len(ours_r) - len(oracle_r)) <= 2
    ok = wav_ok and (not silent) and lengths_equal and corr >= case["correlation_min"] and rms <= case["rms_max"]
    return {
        "ok": ok,
        "correlation": corr,
        "rms": rms,
        "lag": lag,
        "ours_peak": ours_peak,
        "oracle_peak": oracle_peak,
        "silent": silent,
        "message": (
            f"corr {corr:.5f} rms {rms:.1f} lag {lag} "
            f"peak {ours_peak}/{oracle_peak}"
            + (" silent-while-oracle-active" if silent else "")
            + ("" if lengths_equal else f" length-mismatch {len(ours_l)}v{len(oracle_l)}")
        ),
    }


def rom_cases(manifest: dict) -> list[dict]:
    cases = []
    for item in manifest["md_test"]:
        cases.append(
            {
                "id": item["id"],
                "kind": "rom",
                "path": ROOT / "conformance" / "roms" / "md_test" / item["file"],
                "region": item["region"],
                "tier": item["tier"],
                "protocol": item["protocol"],
                "checkpoint_frame": item["checkpoint_frame"],
                "frames": item["frames"],
                "press": item.get("press"),
                "press2": item.get("press2"),
                "pad": item.get("pad"),
            }
        )
    for item in manifest["av_test_roms"]:
        cases.append(
            {
                "id": item["id"],
                "kind": "rom",
                "path": ROOT / "conformance" / "roms" / "av_test_roms" / item["file"],
                "region": item["region"],
                "tier": item["tier"],
                "protocol": item["protocol"],
                "checkpoint_frame": item["checkpoint_frame"],
                "frames": item["frames"],
                "press": item.get("press"),
                "press2": item.get("press2"),
                "pad": item.get("pad"),
            }
        )
    return cases


def cpu_cases(manifest: dict) -> list[dict]:
    cases = []
    for item in manifest["m68000"]:
        cases.append(
            {
                "id": f"m68000/{item['file']}",
                "kind": "cpu",
                "suite": "m68000",
                "tier": item["tier"],
                "protocol": item["protocol"],
                "exception": item.get("exception", False),
                "path": ROOT / "conformance" / "roms" / "m68000" / item["file"],
            }
        )
    for item in manifest["z80"]:
        cases.append(
            {
                "id": f"z80/{item['file']}",
                "kind": "cpu",
                "suite": "z80",
                "tier": item["tier"],
                "protocol": item["protocol"],
                "exception": False,
                "path": ROOT / "conformance" / "roms" / "z80" / item["file"],
            }
        )
    for item in manifest["zexall"]:
        cases.append(
            {
                "id": f"zexall/{item['file']}",
                "kind": "cpu",
                "suite": "zexall",
                "tier": item["tier"],
                "protocol": item["protocol"],
                "exception": False,
                "path": ROOT / "conformance" / "roms" / "zexall" / item["file"],
            }
        )
    return cases


def run_genesis(case: dict, rgb_path: Path, wav_path: Path | None = None) -> subprocess.CompletedProcess:
    rgb_path.parent.mkdir(parents=True, exist_ok=True)
    rgb_path.unlink(missing_ok=True)
    if wav_path is not None:
        wav_path.unlink(missing_ok=True)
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
    if wav_path is not None:
        cmd.extend(["--wav", str(wav_path)])
    if case.get("press"):
        cmd.extend(["--press", str(case["press"])])
    if case.get("press2"):
        cmd.extend(["--press2", str(case["press2"])])
    if case.get("pad"):
        cmd.extend(["--pad", str(case["pad"])])
    cmd.append(str(case["path"]))
    return subprocess.run(
        cmd,
        check=False,
        capture_output=True,
        text=True,
    )


def oracle_self_compare(cases: list[dict]) -> dict:
    results = []
    identical = 0
    for case in cases:
        work_a = REPORTS / "work" / "oracle-a" / case["id"]
        work_b = REPORTS / "work" / "oracle-b" / case["id"]
        a = run_oracle(
            case["path"],
            case["region"],
            case["frames"],
            case["checkpoint_frame"],
            work_a,
            case.get("press"),
            case.get("pad"),
            case.get("press2"),
        )
        b = run_oracle(
            case["path"],
            case["region"],
            case["frames"],
            case["checkpoint_frame"],
            work_b,
            case.get("press"),
            case.get("pad"),
            case.get("press2"),
        )
        if a["width"] != b["width"] or a["height"] != b["height"]:
            diff = a["width"] * a["height"]
            audio_match = False
        else:
            diff = pixel_diff(a["rgb"], b["rgb"])
            audio_match = a["wav_path"].read_bytes() == b["wav_path"].read_bytes()
        ok = diff == 0 and audio_match
        if ok:
            identical += 1
        results.append(
            {
                "id": case["id"],
                "status": "pass" if ok else "fail",
                "pixel_diff": diff,
                "total_pixels": a["width"] * a["height"],
                "width": a["width"],
                "height": a["height"],
                "audio_identical": audio_match,
                "audio_frames": a["audio_frames"],
            }
        )
        print(
            f"oracle-self {case['id']}: pixel_diff={diff}/{a['width'] * a['height']} "
            f"audio_identical={audio_match}"
        )
    return {
        "engine": "oracle",
        "cases": results,
        "identical": identical,
        "total": len(cases),
        "all_identical": identical == len(cases) and len(cases) > 0,
    }


def parse_suite_score(text: str) -> dict | None:
    for line in reversed(text.splitlines()):
        parts = line.split()
        if len(parts) == 6 and parts[0] == "passed" and parts[2] == "failed" and parts[4] == "total":
            return {
                "passed": int(parts[1]),
                "failed": int(parts[3]),
                "total": int(parts[5]),
            }
    return None


def parse_zex_score(text: str) -> dict | None:
    for line in reversed(text.splitlines()):
        parts = line.split()
        if len(parts) == 5 and parts[0] == "zex" and parts[1] == "groups_ok" and parts[3] == "groups_fail":
            return {
                "groups_ok": int(parts[2]),
                "groups_fail": int(parts[4]),
            }
    return None


def genesis_scoreboard(manifest: dict) -> dict:
    results = []
    passing = 0
    verified_m68000_passed = 0
    verified_m68000_total = 0
    verified_z80_passed = 0
    verified_z80_total = 0
    verified_z80_cases_passed = 0
    verified_z80_cases_total = 0
    zex_passed = 0
    zex_total = 0
    audio_passed = 0
    audio_total = 0
    exception_reports = []
    for case in rom_cases(manifest):
        work = REPORTS / "work" / "genesis" / case["id"]
        rgb_path = work / "frame.rgb"
        proc = run_genesis(case, rgb_path)
        message = (proc.stderr or proc.stdout).strip()
        pixel_diff_count = None
        total_pixels = None
        if proc.returncode != 0 or not rgb_path.exists():
            status = "fail"
        else:
            oracle = run_oracle(
                case["path"],
                case["region"],
                case["frames"],
                case["checkpoint_frame"],
                REPORTS / "work" / "oracle-genesis" / case["id"],
                case.get("press"),
                case.get("pad"),
                case.get("press2"),
            )
            ours = rgb_path.read_bytes()
            if oracle["width"] * oracle["height"] * 3 != len(ours):
                pixel_diff_count = oracle["width"] * oracle["height"]
                total_pixels = oracle["width"] * oracle["height"]
                status = "fail"
                message = f"framebuffer size mismatch genesis={len(ours)} oracle={len(oracle['rgb'])}"
            else:
                pixel_diff_count = pixel_diff(oracle["rgb"], ours)
                total_pixels = oracle["width"] * oracle["height"]
                status = "pass" if pixel_diff_count == 0 else "fail"
                message = f"pixel-diff {pixel_diff_count}/{total_pixels}"
        if status == "pass":
            passing += 1
        results.append(
            {
                "id": case["id"],
                "kind": "rom",
                "tier": case["tier"],
                "protocol": case["protocol"],
                "status": status,
                "genesis_exit": proc.returncode,
                "message": message,
                "pixel_diff": pixel_diff_count,
                "total_pixels": total_pixels,
                "checkpoint_frame": case["checkpoint_frame"],
            }
        )
        print(f"genesis {case['id']}: {status} {message}")
    for case in audio_cases(manifest):
        work = REPORTS / "work" / "genesis" / case["id"]
        rgb_path = work / "frame.rgb"
        wav_path = work / "audio.wav"
        proc = run_genesis(case, rgb_path, wav_path)
        message = (proc.stderr or proc.stdout).strip()
        corr = None
        rms = None
        lag = None
        if proc.returncode != 0 or not wav_path.exists():
            status = "fail"
        else:
            oracle = run_oracle(
                case["path"],
                case["region"],
                case["frames"],
                case["checkpoint_frame"],
                REPORTS / "work" / "oracle-genesis" / case["id"],
            )
            compared = compare_audio(wav_path, oracle["wav_path"], case)
            corr = compared["correlation"]
            rms = compared["rms"]
            lag = compared["lag"]
            status = "pass" if compared["ok"] else "fail"
            message = compared["message"]
            repeat = work / "audio-repeat.wav"
            proc_repeat = run_genesis(case, work / "frame-repeat.rgb", repeat)
            if proc_repeat.returncode != 0 or not repeat.exists() or repeat.read_bytes() != wav_path.read_bytes():
                status = "fail"
                message = message + " nondeterministic-wav"
        audio_total += 1
        if status == "pass":
            passing += 1
            audio_passed += 1
        results.append(
            {
                "id": case["id"],
                "kind": "audio",
                "tier": case["tier"],
                "protocol": case["protocol"],
                "status": status,
                "genesis_exit": proc.returncode,
                "message": message,
                "correlation": corr,
                "rms": rms,
                "lag": lag,
                "checkpoint_frame": case["checkpoint_frame"],
            }
        )
        print(f"genesis {case['id']}: {status} {message}")
    for case in cpu_cases(manifest):
        if case["suite"] == "m68000":
            proc = subprocess.run(
                [str(GENESIS), "--m68000-suite", str(case["path"])],
                check=False,
                capture_output=True,
                text=True,
            )
            message = ((proc.stdout or "") + (proc.stderr or "")).strip()
            score = parse_suite_score(proc.stdout or "")
            exception = case.get("exception", False)
            complete = (
                proc.returncode == 0
                and score is not None
                and score["failed"] == 0
                and score["passed"] == score["total"]
                and score["total"] == 2500
            )
            if exception:
                status = "exception"
                exception_reports.append(
                    {
                        "id": case["id"],
                        "score": score,
                        "exit": proc.returncode,
                        "message": message,
                    }
                )
            elif complete:
                status = "pass"
                passing += 1
                verified_m68000_passed += 1
            else:
                status = "fail"
            if not exception:
                verified_m68000_total += 1
            results.append(
                {
                    "id": case["id"],
                    "kind": "cpu",
                    "suite": "m68000",
                    "tier": case["tier"],
                    "protocol": case["protocol"],
                    "status": status,
                    "exception": exception,
                    "genesis_exit": proc.returncode,
                    "message": message,
                    "passed": None if score is None else score["passed"],
                    "failed": None if score is None else score["failed"],
                    "total": None if score is None else score["total"],
                }
            )
            print(f"genesis {case['id']}: {status} {message}")
            continue
        if case["suite"] == "z80":
            proc = subprocess.run(
                [str(GENESIS), "--z80-suite", str(case["path"])],
                check=False,
                capture_output=True,
                text=True,
            )
            message = ((proc.stdout or "") + (proc.stderr or "")).strip()
            score = parse_suite_score(proc.stdout or "")
            complete = (
                proc.returncode == 0
                and score is not None
                and score["failed"] == 0
                and score["passed"] == score["total"]
                and score["total"] == 1000
            )
            verified_z80_total += 1
            if score is not None:
                verified_z80_cases_passed += score["passed"]
                verified_z80_cases_total += score["total"]
            if complete:
                status = "pass"
                passing += 1
                verified_z80_passed += 1
            else:
                status = "fail"
            results.append(
                {
                    "id": case["id"],
                    "kind": "cpu",
                    "suite": "z80",
                    "tier": case["tier"],
                    "protocol": case["protocol"],
                    "status": status,
                    "exception": False,
                    "genesis_exit": proc.returncode,
                    "message": message,
                    "passed": None if score is None else score["passed"],
                    "failed": None if score is None else score["failed"],
                    "total": None if score is None else score["total"],
                }
            )
            if verified_z80_total % 200 == 0 or not complete:
                print(f"genesis {case['id']}: {status} {message.splitlines()[-1] if message else ''}")
            continue
        proc = subprocess.run(
            [str(GENESIS), "--zex", str(case["path"])],
            check=False,
            capture_output=True,
            text=True,
        )
        message = ((proc.stdout or "") + (proc.stderr or "")).strip()
        zex_score = parse_zex_score(proc.stdout or "")
        complete = (
            proc.returncode == 0
            and zex_score is not None
            and zex_score["groups_fail"] == 0
            and zex_score["groups_ok"] == 67
            and "ERROR" not in (proc.stdout or "")
        )
        zex_total += 1
        if complete:
            status = "pass"
            passing += 1
            zex_passed += 1
        else:
            status = "fail"
        results.append(
            {
                "id": case["id"],
                "kind": "cpu",
                "suite": "zexall",
                "tier": case["tier"],
                "protocol": case["protocol"],
                "status": status,
                "exception": False,
                "genesis_exit": proc.returncode,
                "message": message.splitlines()[-1] if message else "",
                "groups_ok": None if zex_score is None else zex_score["groups_ok"],
                "groups_fail": None if zex_score is None else zex_score["groups_fail"],
            }
        )
        print(f"genesis {case['id']}: {status} {message.splitlines()[-1] if message else ''}")
    return {
        "engine": "genesis",
        "phase": PHASE,
        "passing": passing,
        "total": len(results),
        "verified_m68000_passed": verified_m68000_passed,
        "verified_m68000_total": verified_m68000_total,
        "verified_z80_passed": verified_z80_passed,
        "verified_z80_total": verified_z80_total,
        "verified_z80_cases_passed": verified_z80_cases_passed,
        "verified_z80_cases_total": verified_z80_cases_total,
        "zex_passed": zex_passed,
        "zex_total": zex_total,
        "audio_passed": audio_passed,
        "audio_total": audio_total,
        "exceptions": exception_reports,
        "cases": results,
    }


def write_reports(scoreboard: dict, oracle_summary: dict | None) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    json_path = REPORTS / f"phase-{PHASE}.json"
    md_path = REPORTS / f"phase-{PHASE}.md"
    payload = {
        "phase": PHASE,
        "passing": scoreboard["passing"],
        "total": scoreboard["total"],
        "verified_m68000_passed": scoreboard.get("verified_m68000_passed"),
        "verified_m68000_total": scoreboard.get("verified_m68000_total"),
        "verified_z80_passed": scoreboard.get("verified_z80_passed"),
        "verified_z80_total": scoreboard.get("verified_z80_total"),
        "verified_z80_cases_passed": scoreboard.get("verified_z80_cases_passed"),
        "verified_z80_cases_total": scoreboard.get("verified_z80_cases_total"),
        "zex_passed": scoreboard.get("zex_passed"),
        "zex_total": scoreboard.get("zex_total"),
        "audio_passed": scoreboard.get("audio_passed"),
        "audio_total": scoreboard.get("audio_total"),
        "exceptions": scoreboard.get("exceptions"),
        "oracle": oracle_summary,
        "cases": scoreboard["cases"],
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        f"# Phase {PHASE} scoreboard",
        "",
        "Phase 7 implements the SDL3 3.4.22 desktop front end and the MCP server,",
        "then records the final conformance scoreboard.",
        "Earlier CPU, ZEX, VDP framebuffer, audio, joypad, save-state, and rewind",
        "gates still apply. MCP screenshots and SDL3 present captures are compared",
        "against the same canonical RGB888 framebuffer.",
        "",
        f"- Passing conformance cases: **{scoreboard['passing']}** / {scoreboard['total']}",
        f"- Verified m68000 files: **{scoreboard.get('verified_m68000_passed')}** / {scoreboard.get('verified_m68000_total')}",
        f"- Verified z80 files: **{scoreboard.get('verified_z80_passed')}** / {scoreboard.get('verified_z80_total')}",
        f"- Verified z80 cases: **{scoreboard.get('verified_z80_cases_passed')}** / {scoreboard.get('verified_z80_cases_total')}",
        f"- ZEXDOC/ZEXALL: **{scoreboard.get('zex_passed')}** / {scoreboard.get('zex_total')}",
        f"- Audio cases: **{scoreboard.get('audio_passed')}** / {scoreboard.get('audio_total')}",
        f"- Genesis binary: `{GENESIS}`",
        "",
    ]
    if oracle_summary is not None:
        lines.extend(
            [
                "## Oracle self-comparison",
                "",
                f"- Identical ROM cases: **{oracle_summary['identical']}** / {oracle_summary['total']}",
                f"- All identical: `{oracle_summary['all_identical']}`",
                "",
            ]
        )
        for case in oracle_summary["cases"]:
            lines.append(
                f"- `{case['id']}`: {case['status']} "
                f"(pixel-diff {case['pixel_diff']}/{case['total_pixels']}, "
                f"audio_identical={case['audio_identical']})"
            )
        lines.append("")
    lines.extend(["## Genesis conformance", ""])
    rom_cases_out = [c for c in scoreboard["cases"] if c["kind"] == "rom"]
    audio_cases_out = [c for c in scoreboard["cases"] if c["kind"] == "audio"]
    m68000_cases = [c for c in scoreboard["cases"] if c.get("suite") == "m68000"]
    z80_cases = [c for c in scoreboard["cases"] if c.get("suite") == "z80"]
    zex_cases = [c for c in scoreboard["cases"] if c.get("suite") == "zexall"]
    rom_passing = sum(1 for c in rom_cases_out if c["status"] == "pass")
    phase4_roms = [c for c in rom_cases_out if c["id"] in PHASE4_ROMS]
    phase4_passing = sum(1 for c in phase4_roms if c["status"] == "pass")
    input_roms = [c for c in rom_cases_out if str(c["id"]).startswith("inputtest")]
    input_passing = sum(1 for c in input_roms if c["status"] == "pass")
    lines.append(f"- Phase 4 ROM cases: {phase4_passing} / {len(phase4_roms)} passing")
    lines.append(f"- Input ROM cases: {input_passing} / {len(input_roms)} passing")
    lines.append(f"- ROM cases: {len(rom_cases_out)} recorded, {rom_passing} passing")
    lines.append(
        f"- Verified m68000 files: {scoreboard.get('verified_m68000_passed')} / "
        f"{scoreboard.get('verified_m68000_total')} passing"
    )
    lines.append(
        f"- Verified z80 files: {scoreboard.get('verified_z80_passed')} / "
        f"{scoreboard.get('verified_z80_total')} passing"
    )
    lines.append(f"- ZEXDOC/ZEXALL: {scoreboard.get('zex_passed')} / {scoreboard.get('zex_total')} passing")
    lines.append(
        f"- Audio cases: {scoreboard.get('audio_passed')} / {scoreboard.get('audio_total')} passing"
    )
    lines.append("")
    lines.append("### Audio cases")
    lines.append("")
    lines.append(
        "Tolerance: correlation >= 0.95 and RMS <= 1200 after searching lags in [-16, 16]. "
        "The gate fails if genesis.blood is silent while the oracle is active. "
        "Repeated headless captures must be byte-identical."
    )
    lines.append("")
    for case in audio_cases_out:
        lines.append(f"- `{case['id']}`: {case['status']} — {case['message']}")
    lines.append("")
    lines.append("### Documented upstream suite exceptions")
    lines.append("")
    lines.append(
        "`TAS.json.bin` and `TRAPV.json.bin` are executed and reported separately. "
        "They are not counted in the 125-file verified gate."
    )
    lines.append("")
    for item in scoreboard.get("exceptions") or []:
        score = item.get("score") or {}
        lines.append(
            f"- `{item['id']}`: passed {score.get('passed')} failed {score.get('failed')} "
            f"total {score.get('total')} (exit {item['exit']})"
        )
        if item.get("message"):
            lines.append(f"  - {item['message'].splitlines()[0]}")
    lines.append("")
    lines.append("### ROM cases")
    lines.append("")
    for case in rom_cases_out:
        lines.append(f"- `{case['id']}`: {case['status']} — {case['message']}")
    lines.append("")
    lines.append("### SingleStepTests/m68000 scoreboard")
    lines.append("")
    lines.append("| File | Status | Passed | Failed | Total |")
    lines.append("| --- | --- | ---: | ---: | ---: |")
    for case in m68000_cases:
        lines.append(
            f"| `{case['id']}` | {case['status']} | {case.get('passed')} | "
            f"{case.get('failed')} | {case.get('total')} |"
        )
    lines.append("")
    lines.append("### Z80 and bus-arbitration scoreboard")
    lines.append("")
    lines.append(
        "Bus arbitration unit tests cover BUSREQ, RESET, `0xA11100` status, "
        "68000 Z80-window access, the 9-bit bank register, integer master-clock "
        "scheduling, and VBlank Z80 INT."
    )
    lines.append("")
    lines.append("| File | Status | Passed | Failed | Total |")
    lines.append("| --- | --- | ---: | ---: | ---: |")
    for case in z80_cases:
        lines.append(
            f"| `{case['id']}` | {case['status']} | {case.get('passed')} | "
            f"{case.get('failed')} | {case.get('total')} |"
        )
    lines.append("")
    lines.append("### ZEXDOC and ZEXALL")
    lines.append("")
    lines.append("| File | Status | Groups OK | Groups fail |")
    lines.append("| --- | --- | ---: | ---: |")
    for case in zex_cases:
        lines.append(
            f"| `{case['id']}` | {case['status']} | {case.get('groups_ok')} | {case.get('groups_fail')} |"
        )
    lines.append("")
    md_path.write_text("\n".join(lines) + "\n")
    print(f"wrote {md_path}")
    print(f"wrote {json_path}")


def visual_rom_cases(manifest: dict) -> list[dict]:
    return rom_cases(manifest)


def f32(value: float) -> float:
    return struct.unpack("f", struct.pack("f", float(value)))[0]


def sdl_dest_rect(fb_w: int, fb_h: int, win_w: int, win_h: int, mode: int = 0, dar_43: bool = True) -> tuple[int, int, int, int]:
    src_w = f32(f32(fb_h) * f32(4.0) / f32(3.0)) if dar_43 and mode != 2 else f32(fb_w)
    src_h = f32(fb_h)
    scale_x = f32(f32(win_w) / src_w)
    scale_y = f32(f32(win_h) / src_h)
    scale = scale_x if scale_x < scale_y else scale_y
    if mode == 0:
        iscale = int(scale)
        if iscale < 1:
            iscale = 1
        scale = f32(iscale)
        if f32(src_w * scale) > f32(win_w) or f32(src_h * scale) > f32(win_h):
            scale = scale_x if scale_x < scale_y else scale_y
    dst_w = f32(src_w * scale)
    dst_h = f32(src_h * scale)
    dst_x = f32(f32(f32(win_w) - dst_w) * f32(0.5))
    dst_y = f32(f32(f32(win_h) - dst_h) * f32(0.5))
    return int(dst_x), int(dst_y), int(dst_w), int(dst_h)


def expected_sdl_window(oracle_rgb: bytes, fb_w: int, fb_h: int, win_w: int, win_h: int) -> bytes:
    dst_x, dst_y, dst_w, dst_h = sdl_dest_rect(fb_w, fb_h, win_w, win_h)
    out = bytearray(win_w * win_h * 3)
    if dst_w <= 0 or dst_h <= 0:
        return bytes(out)
    incx = (fb_w << 16) // dst_w
    incy = (fb_h << 16) // dst_h
    posy = incy // 2
    for y in range(dst_h):
        sy = posy >> 16
        if sy >= fb_h:
            sy = fb_h - 1
        posy += incy
        wy = dst_y + y
        if wy < 0 or wy >= win_h:
            continue
        posx = incx // 2
        for x in range(dst_w):
            sx = posx >> 16
            if sx >= fb_w:
                sx = fb_w - 1
            posx += incx
            wx = dst_x + x
            if wx < 0 or wx >= win_w:
                continue
            src = (sy * fb_w + sx) * 3
            dst = (wy * win_w + wx) * 3
            out[dst : dst + 3] = oracle_rgb[src : src + 3]
    return bytes(out)


def parse_sdl_meta(stdout: str) -> dict[str, str]:
    meta: dict[str, str] = {}
    for line in stdout.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            meta[key] = value
    return meta


def sdl_env() -> dict[str, str]:
    import os

    env = os.environ.copy()
    if sys.platform.startswith("linux"):
        env.setdefault("DISPLAY", ":1")
        env.setdefault("SDL_VIDEODRIVER", "x11")
    env.setdefault("SDL_AUDIODRIVER", "dummy")
    lib = str(ROOT / "third_party" / "sdl3" / "lib")
    env["LD_LIBRARY_PATH"] = lib + ((":" + env["LD_LIBRARY_PATH"]) if env.get("LD_LIBRARY_PATH") else "")
    return env


def rss_kb(pid: int) -> int:
    if not sys.platform.startswith("linux"):
        return 0
    status = Path(f"/proc/{pid}/status").read_text()
    for line in status.splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
    return 0


def phase7_release_checks(manifest: dict) -> dict:
    import time

    results = {
        "mcp": [],
        "sdl": [],
        "determinism": {},
        "memory": {},
        "ok": True,
    }
    for case in visual_rom_cases(manifest):
        oracle = run_oracle(
            case["path"],
            case["region"],
            case["frames"],
            case["checkpoint_frame"],
            REPORTS / "work" / "oracle-genesis" / case["id"],
            case.get("press"),
            case.get("pad"),
            case.get("press2"),
        )
        mcp_w, mcp_h, mcp_rgb, _png = mcp_capture_rgb(case)
        mcp_diff = pixel_diff(mcp_rgb, oracle["rgb"]) if mcp_w == oracle["width"] and mcp_h == oracle["height"] else oracle["width"] * oracle["height"]
        mcp_ok = mcp_diff == 0
        results["mcp"].append(
            {
                "id": case["id"],
                "status": "pass" if mcp_ok else "fail",
                "pixel_diff": mcp_diff,
                "total_pixels": oracle["width"] * oracle["height"],
            }
        )
        print(f"mcp {case['id']}: {'pass' if mcp_ok else 'fail'} pixel-diff {mcp_diff}/{oracle['width'] * oracle['height']}")
        if not mcp_ok:
            results["ok"] = False

        work = REPORTS / "work" / "sdl" / case["id"]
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
        sdl_ok = False
        sdl_diff = oracle["width"] * oracle["height"]
        message = (proc.stderr or proc.stdout).strip()
        if proc.returncode == 0 and present.exists() and window.exists():
            present_rgb = present.read_bytes()
            window_rgb = window.read_bytes()
            meta = parse_sdl_meta(proc.stdout)
            win_w = int(meta.get("window_width", "0"))
            win_h = int(meta.get("window_height", "0"))
            if len(present_rgb) == len(oracle["rgb"]):
                sdl_diff = pixel_diff(present_rgb, oracle["rgb"])
            window_diff = win_w * win_h
            window_ok = False
            if win_w > 0 and win_h > 0 and len(window_rgb) == win_w * win_h * 3:
                expected = expected_sdl_window(oracle["rgb"], oracle["width"], oracle["height"], win_w, win_h)
                window_diff = pixel_diff(window_rgb, expected)
                window_ok = window_diff == 0
            sdl_ok = sdl_diff == 0 and window_ok and "sdl=3004022" in proc.stdout
            if not window_ok:
                message = f"SDL window scaled picture differs ({window_diff}/{win_w * win_h})"
            elif "sdl=3004022" not in proc.stdout:
                message = "SDL linked version is not 3.4.22"
            else:
                message = f"pixel-diff {sdl_diff}/{oracle['width'] * oracle['height']} window-diff {window_diff}/{win_w * win_h}"
        results["sdl"].append(
            {
                "id": case["id"],
                "status": "pass" if sdl_ok else "fail",
                "pixel_diff": sdl_diff,
                "total_pixels": oracle["width"] * oracle["height"],
                "message": message,
            }
        )
        print(f"sdl {case['id']}: {'pass' if sdl_ok else 'fail'} {message}")
        if not sdl_ok:
            results["ok"] = False

    det_case = next(case for case in visual_rom_cases(manifest) if case["id"] == "testcard")
    rgb_a = REPORTS / "work" / "determinism" / "a.rgb"
    wav_a = REPORTS / "work" / "determinism" / "a.wav"
    rgb_b = REPORTS / "work" / "determinism" / "b.rgb"
    wav_b = REPORTS / "work" / "determinism" / "b.wav"
    run_a = run_genesis(det_case, rgb_a, wav_a)
    run_b = run_genesis(det_case, rgb_b, wav_b)
    det_ok = (
        run_a.returncode == 0
        and run_b.returncode == 0
        and rgb_a.read_bytes() == rgb_b.read_bytes()
        and wav_a.read_bytes() == wav_b.read_bytes()
    )
    results["determinism"] = {
        "status": "pass" if det_ok else "fail",
        "rgb_identical": rgb_a.exists() and rgb_b.exists() and rgb_a.read_bytes() == rgb_b.read_bytes(),
        "wav_identical": wav_a.exists() and wav_b.exists() and wav_a.read_bytes() == wav_b.read_bytes(),
    }
    print(f"determinism testcard: {results['determinism']['status']}")
    if not det_ok:
        results["ok"] = False

    long_rgb = REPORTS / "work" / "memory" / "long.rgb"
    long_rgb.parent.mkdir(parents=True, exist_ok=True)
    long_rgb.unlink(missing_ok=True)
    cmd = [
        str(GENESIS),
        "--headless",
        "--region",
        det_case["region"],
        "--frames",
        "10000",
        "--checkpoint",
        "10000",
        "--rgb",
        str(long_rgb),
        "--rewind-limit",
        "120",
        str(det_case["path"]),
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    samples = []
    while proc.poll() is None:
        samples.append(rss_kb(proc.pid))
        time.sleep(0.25)
    stdout, stderr = proc.communicate()
    if proc.returncode != 0 or not long_rgb.exists():
        mem_ok = False
        message = (stderr or stdout).strip() or "long headless run failed"
        start_rss = samples[0] if samples else 0
        end_rss = samples[-1] if samples else 0
    else:
        warm = samples[len(samples) * 2 // 5] if samples else 0
        late = samples[len(samples) * 9 // 10] if samples else 0
        growth = late - warm
        if sys.platform.startswith("linux"):
            mem_ok = warm > 0 and late > 0 and growth <= 16384 and late <= warm + 16384
        else:
            mem_ok = True
        start_rss = warm
        end_rss = late
        message = f"rss_warm_kb={warm} rss_late_kb={late} growth_kb={growth} frames=10000 rewind_limit=120"
    results["memory"] = {
        "status": "pass" if mem_ok else "fail",
        "rss_start_kb": start_rss,
        "rss_end_kb": end_rss,
        "message": message,
    }
    print(f"memory 10000 frames: {results['memory']['status']} {message}")
    if not mem_ok:
        results["ok"] = False
    return results


def append_phase7_report(release: dict) -> None:
    md_path = REPORTS / f"phase-{PHASE}.md"
    json_path = REPORTS / f"phase-{PHASE}.json"
    payload = json.loads(json_path.read_text())
    payload["phase7"] = release
    json_path.write_text(json.dumps(payload, indent=2) + "\n")
    lines = [
        "",
        "## Phase 7 release checks",
        "",
        "### MCP screenshots",
        "",
    ]
    for case in release["mcp"]:
        lines.append(f"- `{case['id']}`: {case['status']} (pixel-diff {case['pixel_diff']}/{case['total_pixels']})")
    lines.extend(["", "### SDL3 present", ""])
    for case in release["sdl"]:
        lines.append(
            f"- `{case['id']}`: {case['status']} (pixel-diff {case['pixel_diff']}/{case['total_pixels']}) — {case['message']}"
        )
    det = release["determinism"]
    mem = release["memory"]
    lines.extend(
        [
            "",
            "### Determinism and memory",
            "",
            f"- Repeated headless testcard captures: {det['status']} "
            f"(rgb_identical={det['rgb_identical']}, wav_identical={det['wav_identical']})",
            f"- 10,000-frame resident memory: {mem['status']} — {mem['message']}",
            "",
        ]
    )
    md_path.write_text(md_path.read_text() + "\n".join(lines))
    print(f"updated {md_path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["genesis", "oracle"], default="genesis")
    args = parser.parse_args()

    if not ORACLE.exists() or not CORE.exists():
        raise SystemExit("conform: oracle is not built; run ./dev oracle")
    manifest = load_manifest()
    roms = rom_cases(manifest)
    for case in roms:
        if not case["path"].exists():
            raise SystemExit(f"conform: missing ROM {case['path']}")

    if args.engine == "oracle":
        summary = oracle_self_compare(roms)
        out = REPORTS / "phase-4-oracle-self.json"
        REPORTS.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(summary, indent=2) + "\n")
        if not summary["all_identical"]:
            print("conform: oracle self-comparison failed", file=sys.stderr)
            return 1
        print(
            f"conform: oracle self-comparison 100% identical "
            f"({summary['identical']}/{summary['total']} ROM cases)"
        )
        return 0

    if not GENESIS.exists():
        raise SystemExit("conform: genesis binary is missing; run ./dev build")
    version = subprocess.run([str(GENESIS), "--version"], check=False, capture_output=True, text=True)
    if version.returncode != 0 or "genesis" not in version.stdout:
        raise SystemExit("conform: genesis --version failed")

    oracle_summary = oracle_self_compare(roms)
    if not oracle_summary["all_identical"]:
        print("conform: oracle baseline is not self-consistent", file=sys.stderr)
        return 1
    scoreboard = genesis_scoreboard(manifest)
    write_reports(scoreboard, oracle_summary)
    if scoreboard.get("verified_m68000_total") != 125 or scoreboard.get("verified_m68000_passed") != 125:
        print(
            "conform: Phase 7 requires 125/125 verified SingleStepTests/m68000 files",
            file=sys.stderr,
        )
        return 1
    exceptions = {item["id"]: item for item in scoreboard.get("exceptions") or []}
    for required in ("m68000/TAS.json.bin", "m68000/TRAPV.json.bin"):
        item = exceptions.get(required)
        if item is None or item.get("score") is None:
            print(f"conform: {required} must be executed and reported separately", file=sys.stderr)
            return 1
        score = item["score"]
        if item.get("exit") != 0 or score.get("failed") != 0 or score.get("passed") != score.get("total") or score.get("total") != 2500:
            print(f"conform: {required} exception suite must pass cleanly (exit {item.get('exit')}, failed {score.get('failed')})", file=sys.stderr)
            return 1
    rom_total = sum(1 for case in scoreboard["cases"] if case["kind"] == "rom")
    if rom_total != 13:
        print(f"conform: Phase 7 requires 13 ROM cases in the manifest, scoreboard has {rom_total}", file=sys.stderr)
        return 1
    load_failures = [
        case["id"]
        for case in scoreboard["cases"]
        if case["kind"] == "rom" and case["status"] != "pass"
    ]
    if load_failures:
        print(
            "conform: Phase 7 requires every ROM framebuffer, including inputtest, to match the oracle: "
            + ", ".join(load_failures),
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("verified_z80_total") != 1604 or scoreboard.get("verified_z80_passed") != 1604:
        print(
            "conform: Phase 7 requires 1604/1604 SingleStepTests/z80 files",
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("verified_z80_cases_passed") != 1_604_000 or scoreboard.get("verified_z80_cases_total") != 1_604_000:
        print(
            "conform: Phase 7 requires 1604000/1604000 SingleStepTests/z80 cases",
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("zex_total") != 2 or scoreboard.get("zex_passed") != 2:
        print("conform: Phase 7 requires zexdoc.com and zexall.com to report OK", file=sys.stderr)
        return 1
    if scoreboard.get("audio_total") != 3 or scoreboard.get("audio_passed") != 3:
        print("conform: Phase 7 requires 3/3 synthetic FM/DAC/PSG audio cases", file=sys.stderr)
        return 1
    release = phase7_release_checks(manifest)
    append_phase7_report(release)
    if not release["ok"]:
        print("conform: Phase 7 MCP, SDL3, determinism, or memory checks failed", file=sys.stderr)
        return 1
    print(
        f"conform: Phase 7 scoreboard passing={scoreboard['passing']} "
        f"verified_m68000={scoreboard['verified_m68000_passed']}/"
        f"{scoreboard['verified_m68000_total']} "
        f"verified_z80={scoreboard['verified_z80_passed']}/"
        f"{scoreboard['verified_z80_total']} "
        f"zex={scoreboard['zex_passed']}/{scoreboard['zex_total']} "
        f"audio={scoreboard['audio_passed']}/{scoreboard['audio_total']} "
        f"total={scoreboard['total']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
