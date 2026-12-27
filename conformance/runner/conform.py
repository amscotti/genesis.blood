#!/usr/bin/env python3
"""Tiered conformance runner and Phase 1 scoreboard writer."""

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
PHASE = 1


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


def run_genesis(rom: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(GENESIS), "--headless", str(rom)],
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


def genesis_scoreboard(manifest: dict) -> dict:
    results = []
    passing = 0
    for case in rom_cases(manifest):
        proc = run_genesis(case["path"])
        message = (proc.stderr or proc.stdout).strip()
        implemented = proc.returncode == 0
        status = "pass" if implemented else "fail"
        if implemented:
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
            }
        )
        print(f"genesis {case['id']}: exit={proc.returncode} {message}")
    for case in cpu_cases(manifest):
        proc = subprocess.run(
            [str(GENESIS), "--headless", str(case["path"])],
            check=False,
            capture_output=True,
            text=True,
        )
        message = (proc.stderr or proc.stdout).strip()
        status = "exception" if case.get("exception") else "fail"
        results.append(
            {
                "id": case["id"],
                "kind": "cpu",
                "tier": case["tier"],
                "protocol": case["protocol"],
                "status": status,
                "exception": case.get("exception", False),
                "genesis_exit": proc.returncode,
                "message": message,
            }
        )
    return {
        "engine": "genesis",
        "phase": PHASE,
        "passing": passing,
        "total": len(results),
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
        "oracle": oracle_summary,
        "cases": scoreboard["cases"],
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        f"# Phase {PHASE} scoreboard",
        "",
        "Phase 1 loads cartridges, mappers, and battery persistence.",
        "The 68000 is not implemented yet, so `genesis` loads a ROM and then exits",
        "nonzero with `CPU execution not implemented yet`. Conformance stays at zero.",
        "",
        f"- Passing conformance cases: **{scoreboard['passing']}** / {scoreboard['total']}",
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
    rom_fails = [c for c in scoreboard["cases"] if c["kind"] == "rom"]
    cpu_fails = [c for c in scoreboard["cases"] if c["kind"] == "cpu"]
    lines.append(f"- ROM cases: {len(rom_fails)} recorded, 0 passing")
    lines.append(f"- CPU suite files: {len(cpu_fails)} recorded, 0 passing")
    exceptions = [c["id"] for c in cpu_fails if c.get("exception")]
    if exceptions:
        lines.append(
            "- Documented upstream suite exceptions (run and reported separately): "
            + ", ".join(f"`{x}`" for x in exceptions)
        )
    lines.append("")
    lines.append("### ROM cases")
    lines.append("")
    for case in rom_fails:
        lines.append(f"- `{case['id']}`: {case['status']} — {case['message']}")
    lines.append("")
    lines.append("### CPU suites")
    lines.append("")
    lines.append(
        f"{len(cpu_fails)} CPU suite files are fetched, checksum-verified, and listed as failing "
        "because the 68000 and Z80 are not implemented yet."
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
        out = REPORTS / "phase-1-oracle-self.json"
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
    if scoreboard["passing"] != 0:
        print("conform: Phase 1 expected zero passing cases until the 68000 exists", file=sys.stderr)
        return 1
    load_failures = [
        case["id"]
        for case in scoreboard["cases"]
        if case["kind"] == "rom" and "CPU execution not implemented yet" not in case["message"]
    ]
    if load_failures:
        print(
            "conform: Phase 1 ROM cases must load, then fail on unimplemented CPU: "
            + ", ".join(load_failures),
            file=sys.stderr,
        )
        return 1
    print(f"conform: Phase 1 scoreboard passing={scoreboard['passing']} total={scoreboard['total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
