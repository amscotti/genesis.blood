#!/usr/bin/env python3
"""Generate YM2612 lookup tables matching Genesis Plus GX init_tables()."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "ym2612_tables.blood"

ENV_BITS = 10
ENV_LEN = 1 << ENV_BITS
ENV_STEP = 128.0 / ENV_LEN
SIN_BITS = 10
SIN_LEN = 1 << SIN_BITS
TL_RES_LEN = 256
TL_TAB_LEN = 13 * 2 * TL_RES_LEN

LFO_PM_OUTPUT = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [0, 0, 1, 1, 2, 2, 2, 3],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [0, 0, 1, 1, 2, 2, 2, 3],
    [0, 0, 2, 3, 4, 4, 5, 6],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 1],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [0, 0, 0, 1, 1, 1, 1, 2],
    [0, 0, 1, 1, 2, 2, 2, 3],
    [0, 0, 2, 3, 4, 4, 5, 6],
    [0, 0, 4, 6, 8, 8, 0xA, 0xC],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [0, 0, 0, 1, 1, 1, 2, 2],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 2, 2, 2, 3, 4],
    [0, 0, 2, 3, 4, 4, 5, 6],
    [0, 0, 4, 6, 8, 8, 0xA, 0xC],
    [0, 0, 8, 0xC, 0x10, 0x10, 0x14, 0x18],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 2, 2, 2, 2],
    [0, 0, 0, 2, 2, 2, 4, 4],
    [0, 0, 2, 2, 4, 4, 6, 6],
    [0, 0, 2, 4, 4, 4, 6, 8],
    [0, 0, 4, 6, 8, 8, 0xA, 0xC],
    [0, 0, 8, 0xC, 0x10, 0x10, 0x14, 0x18],
    [0, 0, 0x10, 0x18, 0x20, 0x20, 0x28, 0x30],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 4, 4, 4, 4],
    [0, 0, 0, 4, 4, 4, 8, 8],
    [0, 0, 4, 4, 8, 8, 0xC, 0xC],
    [0, 0, 4, 8, 8, 8, 0xC, 0x10],
    [0, 0, 8, 0xC, 0x10, 0x10, 0x14, 0x18],
    [0, 0, 0x10, 0x18, 0x20, 0x20, 0x28, 0x30],
    [0, 0, 0x20, 0x30, 0x40, 0x40, 0x50, 0x60],
]


def fmt_list(values: list[int], per_line: int = 16) -> str:
    lines = []
    for i in range(0, len(values), per_line):
        chunk = ", ".join(str(v) for v in values[i : i + per_line])
        lines.append(f"    {chunk},")
    return "\n".join(lines)


def build_tl_tab() -> list[int]:
    tl_tab = [0] * TL_TAB_LEN
    for x in range(TL_RES_LEN):
        m = (1 << 16) / math.pow(2, (x + 1) * (ENV_STEP / 4.0) / 8.0)
        m = math.floor(m)
        n = int(m)
        n >>= 4
        if n & 1:
            n = (n >> 1) + 1
        else:
            n = n >> 1
        n <<= 2
        tl_tab[x * 2 + 0] = n
        tl_tab[x * 2 + 1] = -tl_tab[x * 2 + 0]
        for i in range(1, 13):
            tl_tab[x * 2 + 0 + i * 2 * TL_RES_LEN] = tl_tab[x * 2 + 0] >> i
            tl_tab[x * 2 + 1 + i * 2 * TL_RES_LEN] = -tl_tab[x * 2 + 0 + i * 2 * TL_RES_LEN]
    return tl_tab


def build_sin_tab() -> list[int]:
    sin_tab = [0] * SIN_LEN
    for i in range(SIN_LEN):
        m = math.sin(((i * 2) + 1) * math.pi / SIN_LEN)
        if m > 0.0:
            o = 8 * math.log(1.0 / m) / math.log(2)
        else:
            o = 8 * math.log(-1.0 / m) / math.log(2)
        o = o / (ENV_STEP / 4)
        n = int(2.0 * o)
        if n & 1:
            n = (n >> 1) + 1
        else:
            n = n >> 1
        sin_tab[i] = n * 2 + (0 if m >= 0.0 else 1)
    return sin_tab


def build_lfo_pm_table() -> list[int]:
    table = [0] * (128 * 8 * 32)
    for i in range(8):
        for fnum in range(128):
            for step in range(8):
                value = 0
                for bit_tmp in range(7):
                    if fnum & (1 << bit_tmp):
                        offset_fnum_bit = bit_tmp * 8
                        value += LFO_PM_OUTPUT[offset_fnum_bit + i][step]
                table[(fnum * 32 * 8) + (i * 32) + step + 0] = value
                table[(fnum * 32 * 8) + (i * 32) + (step ^ 7) + 8] = value
                table[(fnum * 32 * 8) + (i * 32) + step + 16] = -value
                table[(fnum * 32 * 8) + (i * 32) + (step ^ 7) + 24] = -value
    return table


def main() -> None:
    sl_table = [int(db * (4.0 / ENV_STEP)) for db in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 31]]
    eg_inc = [
        0, 1, 0, 1, 0, 1, 0, 1,
        0, 1, 0, 1, 1, 1, 0, 1,
        0, 1, 1, 1, 0, 1, 1, 1,
        0, 1, 1, 1, 1, 1, 1, 1,
        1, 1, 1, 1, 1, 1, 1, 1,
        1, 1, 1, 2, 1, 1, 1, 2,
        1, 2, 1, 2, 1, 2, 1, 2,
        1, 2, 2, 2, 1, 2, 2, 2,
        2, 2, 2, 2, 2, 2, 2, 2,
        2, 2, 2, 4, 2, 2, 2, 4,
        2, 4, 2, 4, 2, 4, 2, 4,
        2, 4, 4, 4, 2, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 8, 4, 4, 4, 8,
        4, 8, 4, 8, 4, 8, 4, 8,
        4, 8, 8, 8, 4, 8, 8, 8,
        8, 8, 8, 8, 8, 8, 8, 8,
        16, 16, 16, 16, 16, 16, 16, 16,
        0, 0, 0, 0, 0, 0, 0, 0,
    ]
    o = lambda a: a * 8
    eg_rate_select = (
        [o(18)] * 32
        + [o(18), o(18), o(2), o(3)]
        + [o(0), o(1), o(2), o(3)] * 11
        + [o(4), o(5), o(6), o(7)]
        + [o(8), o(9), o(10), o(11)]
        + [o(12), o(13), o(14), o(15)]
        + [o(16)] * 4
        + [o(16)] * 32
    )
    eg_rate_shift = (
        [11] * 32
        + [11] * 4
        + [10] * 4
        + [9] * 4
        + [8] * 4
        + [7] * 4
        + [6] * 4
        + [5] * 4
        + [4] * 4
        + [3] * 4
        + [2] * 4
        + [1] * 4
        + [0] * 4
        + [0] * 16
        + [0] * 32
    )
    dt_tab = [
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2,
        2, 3, 3, 3, 4, 4, 4, 5, 5, 6, 6, 7, 8, 8, 8, 8,
        1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5,
        5, 6, 6, 7, 8, 8, 9, 10, 11, 12, 13, 14, 16, 16, 16, 16,
        2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 6, 6, 7,
        8, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 22, 22, 22,
    ]
    opn_fktable = [0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3]
    lfo_samples = [108, 77, 71, 67, 62, 44, 8, 5]
    lfo_ams = [8, 3, 1, 0]
    tl_tab = build_tl_tab()
    sin_tab = build_sin_tab()
    lfo_pm = build_lfo_pm_table()
    text = f"""namespace genesis

/// YM2612 lookup tables generated from the Genesis Plus GX MAME OPN2 core.
priv const YM_SL_TABLE: [u32; 16] = [
{fmt_list(sl_table)}
]

priv const YM_EG_INC: [u8; 152] = [
{fmt_list(eg_inc)}
]

priv const YM_EG_RATE_SELECT: [u8; 128] = [
{fmt_list(eg_rate_select)}
]

priv const YM_EG_RATE_SHIFT: [u8; 128] = [
{fmt_list(eg_rate_shift)}
]

priv const YM_DT_TAB: [u8; 128] = [
{fmt_list(dt_tab)}
]

priv const YM_OPN_FKTABLE: [u8; 16] = [
{fmt_list(opn_fktable)}
]

priv const YM_LFO_SAMPLES_PER_STEP: [u32; 8] = [
{fmt_list(lfo_samples)}
]

priv const YM_LFO_AMS_DEPTH_SHIFT: [u8; 4] = [
{fmt_list(lfo_ams)}
]

priv const YM_TL_TAB: [i32; {len(tl_tab)}] = [
{fmt_list(tl_tab, 12)}
]

priv const YM_SIN_TAB: [u32; {len(sin_tab)}] = [
{fmt_list(sin_tab, 12)}
]

priv const YM_LFO_PM_TABLE: [i32; {len(lfo_pm)}] = [
{fmt_list(lfo_pm, 16)}
]
"""
    OUT.write_text(text)
    print(f"wrote {OUT} tl={len(tl_tab)} sin={len(sin_tab)} pm={len(lfo_pm)}")


if __name__ == "__main__":
    main()
