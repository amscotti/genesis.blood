"""Helpers for invoking the headless Genesis Plus GX oracle."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORACLE = ROOT / "conformance" / "oracle" / "gpgx_oracle"
CORE = ROOT / "conformance" / "oracle" / "genesis_plus_gx_libretro.so"
WORK = ROOT / "conformance" / "reports" / "work"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_oracle(
    rom: Path,
    region: str,
    frames: int,
    checkpoint: int,
    out_dir: Path,
    press: str | None = None,
    pad: str | None = None,
    press2: str | None = None,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    rgb = out_dir / "frame.rgb"
    wav = out_dir / "audio.wav"
    rgb.unlink(missing_ok=True)
    wav.unlink(missing_ok=True)
    save_dir = out_dir / "save"
    system_dir = out_dir / "system"
    cmd = [
        str(ORACLE),
        "--core",
        str(CORE),
        "--rom",
        str(rom),
        "--frames",
        str(frames),
        "--checkpoint",
        str(checkpoint),
        "--region",
        region,
        "--rgb",
        str(rgb),
        "--wav",
        str(wav),
        "--save-dir",
        str(save_dir),
        "--system-dir",
        str(system_dir),
    ]
    if press:
        cmd.extend(["--press", press])
    if press2:
        cmd.extend(["--press2", press2])
    if pad:
        cmd.extend(["--pad", str(pad)])
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"oracle failed for {rom.name}: {proc.stderr.strip()}")
    meta = {}
    for line in proc.stdout.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            meta[k] = v
    width = int(meta["width"])
    height = int(meta["height"])
    rgb_bytes = rgb.read_bytes()
    if len(rgb_bytes) != width * height * 3:
        raise RuntimeError(f"oracle RGB size mismatch for {rom.name}")
    return {
        "width": width,
        "height": height,
        "rgb": rgb_bytes,
        "rgb_path": rgb,
        "wav_path": wav,
        "wav_sha256": sha256_file(wav),
        "audio_frames": int(meta.get("audio_frames", "0")),
        "stdout": proc.stdout,
    }
