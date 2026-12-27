# Phase 2 scoreboard

Phase 2 implements the Motorola 68000. Each verified `SingleStepTests/m68000`
file must pass 2500/2500 on registers, RAM, prefetch, clocks, and bus cycles.
`TAS` and `TRAPV` are documented upstream suite exceptions: they are executed
and reported separately. Z80 suites and hardware ROM framebuffers remain
unimplemented until later phases.

- Passing conformance cases: **125** / 1743
- Verified m68000 files: **125** / 125
- Genesis binary: `/agent/repos/genesis.blood/build/genesis`

## Oracle self-comparison

- Identical ROM cases: **10** / 10
- All identical: `True`

- `vdpfifotesting`: pass (pixel-diff 0/71680, audio_identical=True)
- `spritemaskingtestrom`: pass (pixel-diff 0/57344, audio_identical=True)
- `dma_speed_test_v2`: pass (pixel-diff 0/71680, audio_identical=True)
- `misc_test_v2`: pass (pixel-diff 0/71680, audio_identical=True)
- `test_cpu_speed_v10`: pass (pixel-diff 0/71680, audio_identical=True)
- `test_inst_speed`: pass (pixel-diff 0/71680, audio_identical=True)
- `softchecker`: pass (pixel-diff 0/71680, audio_identical=True)
- `testcard`: pass (pixel-diff 0/71680, audio_identical=True)
- `inputtest`: pass (pixel-diff 0/71680, audio_identical=True)
- `overscan`: pass (pixel-diff 0/71680, audio_identical=True)

## Genesis conformance

- ROM cases: 10 recorded, 0 passing
- Verified m68000 files: 125 / 125 passing
- Z80 / ZEXALL files: 1606 recorded, 0 passing (Phase 3)

### Documented upstream suite exceptions

`TAS.json.bin` and `TRAPV.json.bin` are executed and reported separately. They are not counted in the 125-file verified gate.

- `m68000/TAS.json.bin`: passed 2500 failed 0 total 2500 (exit 0)
  - passed 2500 failed 0 total 2500
- `m68000/TRAPV.json.bin`: passed 2500 failed 0 total 2500 (exit 0)
  - passed 2500 failed 0 total 2500

### ROM cases

- `vdpfifotesting`: fail — genesis: VDP execution not implemented yet
- `spritemaskingtestrom`: fail — genesis: VDP execution not implemented yet
- `dma_speed_test_v2`: fail — genesis: VDP execution not implemented yet
- `misc_test_v2`: fail — genesis: VDP execution not implemented yet
- `test_cpu_speed_v10`: fail — genesis: VDP execution not implemented yet
- `test_inst_speed`: fail — genesis: VDP execution not implemented yet
- `softchecker`: fail — genesis: VDP execution not implemented yet
- `testcard`: fail — genesis: VDP execution not implemented yet
- `inputtest`: fail — genesis: VDP execution not implemented yet
- `overscan`: fail — genesis: VDP execution not implemented yet

### SingleStepTests/m68000 scoreboard

| File | Status | Passed | Failed | Total |
| --- | --- | ---: | ---: | ---: |
| `m68000/ABCD.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADD.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADD.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADD.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADDA.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADDA.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADDX.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADDX.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ADDX.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/AND.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/AND.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/AND.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ANDItoCCR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ANDItoSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASL.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASL.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASL.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ASR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/BCHG.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/BCLR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/BSET.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/BSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/BTST.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/Bcc.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CHK.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CLR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CLR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CLR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CMP.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CMP.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CMP.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CMPA.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/CMPA.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/DBcc.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/DIVS.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/DIVU.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EOR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EOR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EOR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EORItoCCR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EORItoSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EXG.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EXT.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/EXT.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ILLEGAL_LINEA.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ILLEGAL_LINEF.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/JMP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/JSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LEA.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LINK.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSL.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSL.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSL.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/LSR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVE.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVE.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVE.q.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVE.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEA.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEA.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEM.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEM.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEP.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEP.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEfromSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEfromUSP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEtoCCR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEtoSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MOVEtoUSP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MULS.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/MULU.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NBCD.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEG.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEG.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEG.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEGX.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEGX.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NEGX.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NOP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NOT.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NOT.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/NOT.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/OR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/OR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/OR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ORItoCCR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ORItoSR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/PEA.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/RESET.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROL.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROL.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROL.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXL.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXL.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXL.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXR.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXR.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/ROXR.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/RTE.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/RTR.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/RTS.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SBCD.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/STOP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUB.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUB.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUB.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUBA.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUBA.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUBX.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUBX.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SUBX.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/SWAP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/Scc.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/TAS.json.bin` | exception | 2500 | 0 | 2500 |
| `m68000/TRAP.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/TRAPV.json.bin` | exception | 2500 | 0 | 2500 |
| `m68000/TST.b.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/TST.l.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/TST.w.json.bin` | pass | 2500 | 0 | 2500 |
| `m68000/UNLINK.json.bin` | pass | 2500 | 0 | 2500 |

### Z80 suites

1606 Z80 and ZEXALL files are fetched and checksum-verified. They fail because the Z80 is not implemented yet.

## Local gates

- `./dev check`: pass
- `./dev lint`: pass (`0 lint findings`)
- `./dev format`: pass (`0 lint findings`)
- `BLOOD_NO_VERDICT_CACHE=1 ./dev test`: pass (`listed=0 picked=52 executed=52 passed=52 failed=0 skipped=0 refused=0`)
- `./dev build`: pass (`build/genesis`)
- `./dev oracle`: pass (pinned Genesis Plus GX built; all manifest files verified)
- `./dev conform`: pass (`passing=125 verified_m68000=125/125 total=1743`; TAS and TRAPV executed separately at 2500/2500)

## Phase 2 validation

- All 125 verified `SingleStepTests/m68000` instruction files pass 2500/2500 on registers, RAM, prefetch, clocks, and bus cycles, including `re`/`we` address-error cycles.
- `TAS.json.bin` and `TRAPV.json.bin` were executed and reported separately as documented upstream suite exceptions (each 2500/2500). Unit tests verify Genesis TAS write-back suppression with flags still updated, suite TAS write-back, and TRAPV dispatch.
- Unit tests verify reset vectors (`SSP` from `0x000000`, `PC` from `0x000004`), interrupt masks 1–7, level-7 NMI edge trigger, trace, privilege violation, and illegal-instruction vectoring through `0x0010`.
- No tests were skipped. ROM cases load, then fail loudly with `VDP execution not implemented yet`.

## Comparison screenshots

3x nearest-neighbor side-by-side PNGs (`genesis.blood` vs Genesis Plus GX, labeled with pixel-diff counts) are under `conformance/reports/screenshots/phase-2/`. The left frame is blank because Phase 2 loads the cartridge and then stops before VDP output.

- `vdpfifotesting-vs-oracle.png` pixel-diff 71680/71680
- `spritemaskingtestrom-vs-oracle.png` pixel-diff 57344/57344
- `dma_speed_test_v2-vs-oracle.png` pixel-diff 71680/71680
- `misc_test_v2-vs-oracle.png` pixel-diff 71680/71680
- `test_cpu_speed_v10-vs-oracle.png` pixel-diff 71680/71680
- `test_inst_speed-vs-oracle.png` pixel-diff 71680/71680
- `softchecker-vs-oracle.png` pixel-diff 71680/71680
- `testcard-vs-oracle.png` pixel-diff 71680/71680
- `inputtest-vs-oracle.png` pixel-diff 71680/71680
- `overscan-vs-oracle.png` pixel-diff 71680/71680

