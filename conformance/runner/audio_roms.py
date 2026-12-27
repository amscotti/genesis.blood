#!/usr/bin/env python3
"""Build synthetic Mega Drive ROMs that exercise YM2612 FM/DAC and SN76489 PSG."""

from __future__ import annotations

from pathlib import Path


def _header(rom: bytearray, title: str) -> None:
    rom[0x100:0x110] = b"SEGA MEGA DRIVE "
    rom[0x110:0x120] = b"(C)BLOOD 2026   "
    name = title.encode("ascii")[:48].ljust(48, b" ")
    rom[0x120:0x150] = name
    rom[0x150:0x180] = name
    rom[0x180:0x18E] = b"GM 00000000-00"
    rom[0x18E:0x190] = b"\x00\x00"
    rom[0x190:0x1A0] = b"J               "
    rom[0x1A0:0x1A4] = (0).to_bytes(4, "big")
    rom[0x1A4:0x1A8] = (len(rom) - 1).to_bytes(4, "big")
    rom[0x1A8:0x1AC] = (0x00FF0000).to_bytes(4, "big")
    rom[0x1AC:0x1B0] = (0x00FFFFFF).to_bytes(4, "big")
    rom[0x1B0:0x1BC] = b"RA          "
    rom[0x1F0:0x1F3] = b"JUE"


def _emit(code: bytearray, data: bytes) -> None:
    code.extend(data)


def _move_w_imm_abs(code: bytearray, imm: int, addr: int) -> None:
    _emit(code, b"\x33\xfc" + imm.to_bytes(2, "big") + addr.to_bytes(4, "big"))


def _move_b_imm_abs(code: bytearray, imm: int, addr: int) -> None:
    _emit(code, b"\x13\xfc" + bytes([0x00, imm & 0xFF]) + addr.to_bytes(4, "big"))


def _fm(code: bytearray, reg: int, value: int, port: int = 0) -> None:
    _move_b_imm_abs(code, reg, 0xA04000 + port)
    _move_b_imm_abs(code, value, 0xA04001 + port)


def _wait_bus(code: bytearray) -> None:
    _move_w_imm_abs(code, 0x0100, 0xA11200)
    _move_w_imm_abs(code, 0x0100, 0xA11100)
    loop = len(code)
    _emit(code, b"\x10\x39" + (0x00A11100).to_bytes(4, "big"))
    _emit(code, b"\x08\x00\x00\x00")
    disp = loop - (len(code) + 2)
    _emit(code, b"\x66" + disp.to_bytes(1, "big", signed=True))


def _program(kind: str) -> bytes:
    code = bytearray()
    _wait_bus(code)
    if kind == "fm":
        _fm(code, 0x22, 0x00)
        _fm(code, 0x27, 0x00)
        _fm(code, 0x30, 0x01)
        _fm(code, 0x34, 0x01)
        _fm(code, 0x38, 0x01)
        _fm(code, 0x3C, 0x01)
        _fm(code, 0x40, 0x10)
        _fm(code, 0x44, 0x10)
        _fm(code, 0x48, 0x10)
        _fm(code, 0x4C, 0x00)
        _fm(code, 0x50, 0x1F)
        _fm(code, 0x54, 0x1F)
        _fm(code, 0x58, 0x1F)
        _fm(code, 0x5C, 0x1F)
        _fm(code, 0x80, 0x0F)
        _fm(code, 0x84, 0x0F)
        _fm(code, 0x88, 0x0F)
        _fm(code, 0x8C, 0x0F)
        _fm(code, 0xA4, 0x22)
        _fm(code, 0xA0, 0x69)
        _fm(code, 0xB0, 0x07)
        _fm(code, 0xB4, 0xC0)
        _fm(code, 0x28, 0xF0)
    elif kind == "dac":
        _fm(code, 0x2B, 0x80)
        loop = len(code)
        for sample in (0x00, 0x40, 0x80, 0xC0, 0xFF, 0xC0, 0x80, 0x40):
            _fm(code, 0x2A, sample)
            # Hold each PCM step long enough for a clean staircase at 44.1 kHz.
            _emit(code, b"\x30\x3C\x00\x40")  # move.w #$0040,d0
            delay = len(code)
            _emit(code, b"\x51\xC8")  # dbra d0
            disp = delay - len(code)
            _emit(code, disp.to_bytes(2, "big", signed=True))
        disp = loop - (len(code) + 2)
        _emit(code, b"\x60\x00" + disp.to_bytes(2, "big", signed=True))
        return bytes(code)
    elif kind == "psg":
        _move_b_imm_abs(code, 0x80, 0xC00011)
        _move_b_imm_abs(code, 0x10, 0xC00011)
        _move_b_imm_abs(code, 0x90, 0xC00011)
        _move_b_imm_abs(code, 0xE4, 0xC00011)
        _move_b_imm_abs(code, 0xF0, 0xC00011)
    else:
        raise ValueError(kind)
    loop = len(code)
    _emit(code, b"\x60\xfe")
    return bytes(code)


def build_rom(kind: str) -> bytes:
    rom = bytearray(0x4000)
    rom[0:4] = (0x00FFFE00).to_bytes(4, "big")
    rom[4:8] = (0x00000200).to_bytes(4, "big")
    program = _program(kind)
    rom[0x200 : 0x200 + len(program)] = program
    titles = {"fm": "BLOOD FM TONE", "dac": "BLOOD DAC PCM", "psg": "BLOOD PSG TONE"}
    _header(rom, titles[kind])
    return bytes(rom)


def write_roms(out_dir: Path) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for kind, name in (("fm", "fm_tone.md"), ("dac", "dac_pcm.md"), ("psg", "psg_tone.md")):
        path = out_dir / name
        path.write_bytes(build_rom(kind))
        paths[kind] = path
    return paths


if __name__ == "__main__":
    write_roms(Path("conformance/reports/work/audio-roms"))
