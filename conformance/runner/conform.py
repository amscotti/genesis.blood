#!/usr/bin/env python3
"""Tiered conformance runner and Phase 4 scoreboard writer."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

from oracle_run import CORE, ORACLE, ROOT, run_oracle, sha256_file
from pngutil import pixel_diff

MANIFEST = ROOT / "conformance" / "manifest.toml"
REPORTS = ROOT / "conformance" / "reports"
GENESIS = ROOT / "build" / "genesis"
PHASE = 4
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


def run_genesis(case: dict, rgb_path: Path) -> subprocess.CompletedProcess:
    rgb_path.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(
        [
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
            str(case["path"]),
        ],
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
        )
        b = run_oracle(
            case["path"],
            case["region"],
            case["frames"],
            case["checkpoint_frame"],
            work_b,
            case.get("press"),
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
    exception_reports = []
    for case in rom_cases(manifest):
        work = REPORTS / "work" / "genesis" / case["id"]
        rgb_path = work / "frame.rgb"
        proc = run_genesis(case, rgb_path)
        message = (proc.stderr or proc.stdout).strip()
        pixel_diff_count = None
        total_pixels = None
        if case["id"] not in PHASE4_ROMS:
            status = "phase-6"
            message = "inputtest button checkpoints are Phase 6"
        elif proc.returncode != 0 or not rgb_path.exists():
            status = "fail"
        else:
            oracle = run_oracle(
                case["path"],
                case["region"],
                case["frames"],
                case["checkpoint_frame"],
                REPORTS / "work" / "oracle-genesis" / case["id"],
                case.get("press"),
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
                and score["total"] > 0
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
            and zex_score["groups_ok"] > 0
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
        "exceptions": scoreboard.get("exceptions"),
        "oracle": oracle_summary,
        "cases": scoreboard["cases"],
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        f"# Phase {PHASE} scoreboard",
        "",
        "Phase 4 implements YM7101 VDP rendering and DMA.",
        "VDP, DMA, sprite, and timing hardware test ROMs must match the Genesis Plus GX",
        "oracle framebuffer at the manifest checkpoint with 0 differing pixels.",
        "Earlier `SingleStepTests/m68000`, `SingleStepTests/z80`, ZEXDOC, and ZEXALL gates still apply.",
        "`inputtest.bin` button checkpoints remain Phase 6.",
        "",
        f"- Passing conformance cases: **{scoreboard['passing']}** / {scoreboard['total']}",
        f"- Verified m68000 files: **{scoreboard.get('verified_m68000_passed')}** / {scoreboard.get('verified_m68000_total')}",
        f"- Verified z80 files: **{scoreboard.get('verified_z80_passed')}** / {scoreboard.get('verified_z80_total')}",
        f"- Verified z80 cases: **{scoreboard.get('verified_z80_cases_passed')}** / {scoreboard.get('verified_z80_cases_total')}",
        f"- ZEXDOC/ZEXALL: **{scoreboard.get('zex_passed')}** / {scoreboard.get('zex_total')}",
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
    m68000_cases = [c for c in scoreboard["cases"] if c.get("suite") == "m68000"]
    z80_cases = [c for c in scoreboard["cases"] if c.get("suite") == "z80"]
    zex_cases = [c for c in scoreboard["cases"] if c.get("suite") == "zexall"]
    rom_passing = sum(1 for c in rom_cases_out if c["status"] == "pass")
    phase4_roms = [c for c in rom_cases_out if c["id"] in PHASE4_ROMS]
    phase4_passing = sum(1 for c in phase4_roms if c["status"] == "pass")
    lines.append(f"- Phase 4 ROM cases: {phase4_passing} / {len(phase4_roms)} passing")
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
            "conform: Phase 4 requires 125/125 verified SingleStepTests/m68000 files",
            file=sys.stderr,
        )
        return 1
    exceptions = {item["id"]: item for item in scoreboard.get("exceptions") or []}
    for required in ("m68000/TAS.json.bin", "m68000/TRAPV.json.bin"):
        item = exceptions.get(required)
        if item is None or item.get("score") is None:
            print(f"conform: {required} must be executed and reported separately", file=sys.stderr)
            return 1
    load_failures = [
        case["id"]
        for case in scoreboard["cases"]
        if case["kind"] == "rom" and case["id"] in PHASE4_ROMS and case["status"] != "pass"
    ]
    if load_failures:
        print(
            "conform: Phase 4 ROM framebuffers must match the oracle: "
            + ", ".join(load_failures),
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("verified_z80_total") != 1604 or scoreboard.get("verified_z80_passed") != 1604:
        print(
            "conform: Phase 4 requires 1604/1604 SingleStepTests/z80 files",
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("verified_z80_cases_passed") != 1_604_000 or scoreboard.get("verified_z80_cases_total") != 1_604_000:
        print(
            "conform: Phase 4 requires 1604000/1604000 SingleStepTests/z80 cases",
            file=sys.stderr,
        )
        return 1
    if scoreboard.get("zex_total") != 2 or scoreboard.get("zex_passed") != 2:
        print("conform: Phase 4 requires zexdoc.com and zexall.com to report OK", file=sys.stderr)
        return 1
    print(
        f"conform: Phase 4 scoreboard passing={scoreboard['passing']} "
        f"verified_m68000={scoreboard['verified_m68000_passed']}/"
        f"{scoreboard['verified_m68000_total']} "
        f"verified_z80={scoreboard['verified_z80_passed']}/"
        f"{scoreboard['verified_z80_total']} "
        f"zex={scoreboard['zex_passed']}/{scoreboard['zex_total']} "
        f"total={scoreboard['total']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
