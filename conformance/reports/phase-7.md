# Phase 7 scoreboard

Phase 7 implements the SDL3 3.4.22 desktop front end and the MCP server,
then records the final conformance scoreboard.
Earlier CPU, ZEX, VDP framebuffer, audio, joypad, save-state, and rewind
gates still apply. MCP screenshots and SDL3 present captures are compared
against the same canonical RGB888 framebuffer.

- Passing conformance cases: **1747** / 1749
- Verified m68000 files: **125** / 125
- Verified z80 files: **1604** / 1604
- Verified z80 cases: **1604000** / 1604000
- ZEXDOC/ZEXALL: **2** / 2
- Audio cases: **3** / 3
- Genesis binary: `/agent/repos/genesis.blood/build/genesis`

## Oracle self-comparison

- Identical ROM cases: **13** / 13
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
- `inputtest_3b_combo`: pass (pixel-diff 0/71680, audio_identical=True)
- `inputtest_6b_xyz`: pass (pixel-diff 0/71680, audio_identical=True)
- `inputtest_6b_all`: pass (pixel-diff 0/71680, audio_identical=True)
- `overscan`: pass (pixel-diff 0/71680, audio_identical=True)

## Genesis conformance

- Phase 4 ROM cases: 9 / 9 passing
- Input ROM cases: 4 / 4 passing
- ROM cases: 13 recorded, 13 passing
- Verified m68000 files: 125 / 125 passing
- Verified z80 files: 1604 / 1604 passing
- ZEXDOC/ZEXALL: 2 / 2 passing
- Audio cases: 3 / 3 passing

### Audio cases

Tolerance: correlation >= 0.95 and RMS <= 1200 after searching lags in [-16, 16]. The gate fails if genesis.blood is silent while the oracle is active. Repeated headless captures must be byte-identical.

- `fm_tone`: pass — corr 0.99999 rms 28.2 lag -6 peak 9105/9074
- `dac_pcm`: pass — corr 0.99407 rms 543.8 lag -6 peak 8392/8404
- `psg_tone`: pass — corr 0.98503 rms 493.3 lag -6 peak 7184/7161

### Documented upstream suite exceptions

`TAS.json.bin` and `TRAPV.json.bin` are executed and reported separately. They are not counted in the 125-file verified gate.

- `m68000/TAS.json.bin`: passed 2500 failed 0 total 2500 (exit 0)
  - passed 2500 failed 0 total 2500
- `m68000/TRAPV.json.bin`: passed 2500 failed 0 total 2500 (exit 0)
  - passed 2500 failed 0 total 2500

### ROM cases

- `vdpfifotesting`: pass — pixel-diff 0/71680
- `spritemaskingtestrom`: pass — pixel-diff 0/57344
- `dma_speed_test_v2`: pass — pixel-diff 0/71680
- `misc_test_v2`: pass — pixel-diff 0/71680
- `test_cpu_speed_v10`: pass — pixel-diff 0/71680
- `test_inst_speed`: pass — pixel-diff 0/71680
- `softchecker`: pass — pixel-diff 0/71680
- `testcard`: pass — pixel-diff 0/71680
- `inputtest`: pass — pixel-diff 0/71680
- `inputtest_3b_combo`: pass — pixel-diff 0/71680
- `inputtest_6b_xyz`: pass — pixel-diff 0/71680
- `inputtest_6b_all`: pass — pixel-diff 0/71680
- `overscan`: pass — pixel-diff 0/71680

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

### Z80 and bus-arbitration scoreboard

Bus arbitration unit tests cover BUSREQ, RESET, `0xA11100` status, 68000 Z80-window access, the 9-bit bank register, integer master-clock scheduling, and VBlank Z80 INT.

| File | Status | Passed | Failed | Total |
| --- | --- | ---: | ---: | ---: |
| `z80/00.json` | pass | 1000 | 0 | 1000 |
| `z80/01.json` | pass | 1000 | 0 | 1000 |
| `z80/02.json` | pass | 1000 | 0 | 1000 |
| `z80/03.json` | pass | 1000 | 0 | 1000 |
| `z80/04.json` | pass | 1000 | 0 | 1000 |
| `z80/05.json` | pass | 1000 | 0 | 1000 |
| `z80/06.json` | pass | 1000 | 0 | 1000 |
| `z80/07.json` | pass | 1000 | 0 | 1000 |
| `z80/08.json` | pass | 1000 | 0 | 1000 |
| `z80/09.json` | pass | 1000 | 0 | 1000 |
| `z80/0a.json` | pass | 1000 | 0 | 1000 |
| `z80/0b.json` | pass | 1000 | 0 | 1000 |
| `z80/0c.json` | pass | 1000 | 0 | 1000 |
| `z80/0d.json` | pass | 1000 | 0 | 1000 |
| `z80/0e.json` | pass | 1000 | 0 | 1000 |
| `z80/0f.json` | pass | 1000 | 0 | 1000 |
| `z80/10.json` | pass | 1000 | 0 | 1000 |
| `z80/11.json` | pass | 1000 | 0 | 1000 |
| `z80/12.json` | pass | 1000 | 0 | 1000 |
| `z80/13.json` | pass | 1000 | 0 | 1000 |
| `z80/14.json` | pass | 1000 | 0 | 1000 |
| `z80/15.json` | pass | 1000 | 0 | 1000 |
| `z80/16.json` | pass | 1000 | 0 | 1000 |
| `z80/17.json` | pass | 1000 | 0 | 1000 |
| `z80/18.json` | pass | 1000 | 0 | 1000 |
| `z80/19.json` | pass | 1000 | 0 | 1000 |
| `z80/1a.json` | pass | 1000 | 0 | 1000 |
| `z80/1b.json` | pass | 1000 | 0 | 1000 |
| `z80/1c.json` | pass | 1000 | 0 | 1000 |
| `z80/1d.json` | pass | 1000 | 0 | 1000 |
| `z80/1e.json` | pass | 1000 | 0 | 1000 |
| `z80/1f.json` | pass | 1000 | 0 | 1000 |
| `z80/20.json` | pass | 1000 | 0 | 1000 |
| `z80/21.json` | pass | 1000 | 0 | 1000 |
| `z80/22.json` | pass | 1000 | 0 | 1000 |
| `z80/23.json` | pass | 1000 | 0 | 1000 |
| `z80/24.json` | pass | 1000 | 0 | 1000 |
| `z80/25.json` | pass | 1000 | 0 | 1000 |
| `z80/26.json` | pass | 1000 | 0 | 1000 |
| `z80/27.json` | pass | 1000 | 0 | 1000 |
| `z80/28.json` | pass | 1000 | 0 | 1000 |
| `z80/29.json` | pass | 1000 | 0 | 1000 |
| `z80/2a.json` | pass | 1000 | 0 | 1000 |
| `z80/2b.json` | pass | 1000 | 0 | 1000 |
| `z80/2c.json` | pass | 1000 | 0 | 1000 |
| `z80/2d.json` | pass | 1000 | 0 | 1000 |
| `z80/2e.json` | pass | 1000 | 0 | 1000 |
| `z80/2f.json` | pass | 1000 | 0 | 1000 |
| `z80/30.json` | pass | 1000 | 0 | 1000 |
| `z80/31.json` | pass | 1000 | 0 | 1000 |
| `z80/32.json` | pass | 1000 | 0 | 1000 |
| `z80/33.json` | pass | 1000 | 0 | 1000 |
| `z80/34.json` | pass | 1000 | 0 | 1000 |
| `z80/35.json` | pass | 1000 | 0 | 1000 |
| `z80/36.json` | pass | 1000 | 0 | 1000 |
| `z80/37.json` | pass | 1000 | 0 | 1000 |
| `z80/38.json` | pass | 1000 | 0 | 1000 |
| `z80/39.json` | pass | 1000 | 0 | 1000 |
| `z80/3a.json` | pass | 1000 | 0 | 1000 |
| `z80/3b.json` | pass | 1000 | 0 | 1000 |
| `z80/3c.json` | pass | 1000 | 0 | 1000 |
| `z80/3d.json` | pass | 1000 | 0 | 1000 |
| `z80/3e.json` | pass | 1000 | 0 | 1000 |
| `z80/3f.json` | pass | 1000 | 0 | 1000 |
| `z80/40.json` | pass | 1000 | 0 | 1000 |
| `z80/41.json` | pass | 1000 | 0 | 1000 |
| `z80/42.json` | pass | 1000 | 0 | 1000 |
| `z80/43.json` | pass | 1000 | 0 | 1000 |
| `z80/44.json` | pass | 1000 | 0 | 1000 |
| `z80/45.json` | pass | 1000 | 0 | 1000 |
| `z80/46.json` | pass | 1000 | 0 | 1000 |
| `z80/47.json` | pass | 1000 | 0 | 1000 |
| `z80/48.json` | pass | 1000 | 0 | 1000 |
| `z80/49.json` | pass | 1000 | 0 | 1000 |
| `z80/4a.json` | pass | 1000 | 0 | 1000 |
| `z80/4b.json` | pass | 1000 | 0 | 1000 |
| `z80/4c.json` | pass | 1000 | 0 | 1000 |
| `z80/4d.json` | pass | 1000 | 0 | 1000 |
| `z80/4e.json` | pass | 1000 | 0 | 1000 |
| `z80/4f.json` | pass | 1000 | 0 | 1000 |
| `z80/50.json` | pass | 1000 | 0 | 1000 |
| `z80/51.json` | pass | 1000 | 0 | 1000 |
| `z80/52.json` | pass | 1000 | 0 | 1000 |
| `z80/53.json` | pass | 1000 | 0 | 1000 |
| `z80/54.json` | pass | 1000 | 0 | 1000 |
| `z80/55.json` | pass | 1000 | 0 | 1000 |
| `z80/56.json` | pass | 1000 | 0 | 1000 |
| `z80/57.json` | pass | 1000 | 0 | 1000 |
| `z80/58.json` | pass | 1000 | 0 | 1000 |
| `z80/59.json` | pass | 1000 | 0 | 1000 |
| `z80/5a.json` | pass | 1000 | 0 | 1000 |
| `z80/5b.json` | pass | 1000 | 0 | 1000 |
| `z80/5c.json` | pass | 1000 | 0 | 1000 |
| `z80/5d.json` | pass | 1000 | 0 | 1000 |
| `z80/5e.json` | pass | 1000 | 0 | 1000 |
| `z80/5f.json` | pass | 1000 | 0 | 1000 |
| `z80/60.json` | pass | 1000 | 0 | 1000 |
| `z80/61.json` | pass | 1000 | 0 | 1000 |
| `z80/62.json` | pass | 1000 | 0 | 1000 |
| `z80/63.json` | pass | 1000 | 0 | 1000 |
| `z80/64.json` | pass | 1000 | 0 | 1000 |
| `z80/65.json` | pass | 1000 | 0 | 1000 |
| `z80/66.json` | pass | 1000 | 0 | 1000 |
| `z80/67.json` | pass | 1000 | 0 | 1000 |
| `z80/68.json` | pass | 1000 | 0 | 1000 |
| `z80/69.json` | pass | 1000 | 0 | 1000 |
| `z80/6a.json` | pass | 1000 | 0 | 1000 |
| `z80/6b.json` | pass | 1000 | 0 | 1000 |
| `z80/6c.json` | pass | 1000 | 0 | 1000 |
| `z80/6d.json` | pass | 1000 | 0 | 1000 |
| `z80/6e.json` | pass | 1000 | 0 | 1000 |
| `z80/6f.json` | pass | 1000 | 0 | 1000 |
| `z80/70.json` | pass | 1000 | 0 | 1000 |
| `z80/71.json` | pass | 1000 | 0 | 1000 |
| `z80/72.json` | pass | 1000 | 0 | 1000 |
| `z80/73.json` | pass | 1000 | 0 | 1000 |
| `z80/74.json` | pass | 1000 | 0 | 1000 |
| `z80/75.json` | pass | 1000 | 0 | 1000 |
| `z80/76.json` | pass | 1000 | 0 | 1000 |
| `z80/77.json` | pass | 1000 | 0 | 1000 |
| `z80/78.json` | pass | 1000 | 0 | 1000 |
| `z80/79.json` | pass | 1000 | 0 | 1000 |
| `z80/7a.json` | pass | 1000 | 0 | 1000 |
| `z80/7b.json` | pass | 1000 | 0 | 1000 |
| `z80/7c.json` | pass | 1000 | 0 | 1000 |
| `z80/7d.json` | pass | 1000 | 0 | 1000 |
| `z80/7e.json` | pass | 1000 | 0 | 1000 |
| `z80/7f.json` | pass | 1000 | 0 | 1000 |
| `z80/80.json` | pass | 1000 | 0 | 1000 |
| `z80/81.json` | pass | 1000 | 0 | 1000 |
| `z80/82.json` | pass | 1000 | 0 | 1000 |
| `z80/83.json` | pass | 1000 | 0 | 1000 |
| `z80/84.json` | pass | 1000 | 0 | 1000 |
| `z80/85.json` | pass | 1000 | 0 | 1000 |
| `z80/86.json` | pass | 1000 | 0 | 1000 |
| `z80/87.json` | pass | 1000 | 0 | 1000 |
| `z80/88.json` | pass | 1000 | 0 | 1000 |
| `z80/89.json` | pass | 1000 | 0 | 1000 |
| `z80/8a.json` | pass | 1000 | 0 | 1000 |
| `z80/8b.json` | pass | 1000 | 0 | 1000 |
| `z80/8c.json` | pass | 1000 | 0 | 1000 |
| `z80/8d.json` | pass | 1000 | 0 | 1000 |
| `z80/8e.json` | pass | 1000 | 0 | 1000 |
| `z80/8f.json` | pass | 1000 | 0 | 1000 |
| `z80/90.json` | pass | 1000 | 0 | 1000 |
| `z80/91.json` | pass | 1000 | 0 | 1000 |
| `z80/92.json` | pass | 1000 | 0 | 1000 |
| `z80/93.json` | pass | 1000 | 0 | 1000 |
| `z80/94.json` | pass | 1000 | 0 | 1000 |
| `z80/95.json` | pass | 1000 | 0 | 1000 |
| `z80/96.json` | pass | 1000 | 0 | 1000 |
| `z80/97.json` | pass | 1000 | 0 | 1000 |
| `z80/98.json` | pass | 1000 | 0 | 1000 |
| `z80/99.json` | pass | 1000 | 0 | 1000 |
| `z80/9a.json` | pass | 1000 | 0 | 1000 |
| `z80/9b.json` | pass | 1000 | 0 | 1000 |
| `z80/9c.json` | pass | 1000 | 0 | 1000 |
| `z80/9d.json` | pass | 1000 | 0 | 1000 |
| `z80/9e.json` | pass | 1000 | 0 | 1000 |
| `z80/9f.json` | pass | 1000 | 0 | 1000 |
| `z80/a0.json` | pass | 1000 | 0 | 1000 |
| `z80/a1.json` | pass | 1000 | 0 | 1000 |
| `z80/a2.json` | pass | 1000 | 0 | 1000 |
| `z80/a3.json` | pass | 1000 | 0 | 1000 |
| `z80/a4.json` | pass | 1000 | 0 | 1000 |
| `z80/a5.json` | pass | 1000 | 0 | 1000 |
| `z80/a6.json` | pass | 1000 | 0 | 1000 |
| `z80/a7.json` | pass | 1000 | 0 | 1000 |
| `z80/a8.json` | pass | 1000 | 0 | 1000 |
| `z80/a9.json` | pass | 1000 | 0 | 1000 |
| `z80/aa.json` | pass | 1000 | 0 | 1000 |
| `z80/ab.json` | pass | 1000 | 0 | 1000 |
| `z80/ac.json` | pass | 1000 | 0 | 1000 |
| `z80/ad.json` | pass | 1000 | 0 | 1000 |
| `z80/ae.json` | pass | 1000 | 0 | 1000 |
| `z80/af.json` | pass | 1000 | 0 | 1000 |
| `z80/b0.json` | pass | 1000 | 0 | 1000 |
| `z80/b1.json` | pass | 1000 | 0 | 1000 |
| `z80/b2.json` | pass | 1000 | 0 | 1000 |
| `z80/b3.json` | pass | 1000 | 0 | 1000 |
| `z80/b4.json` | pass | 1000 | 0 | 1000 |
| `z80/b5.json` | pass | 1000 | 0 | 1000 |
| `z80/b6.json` | pass | 1000 | 0 | 1000 |
| `z80/b7.json` | pass | 1000 | 0 | 1000 |
| `z80/b8.json` | pass | 1000 | 0 | 1000 |
| `z80/b9.json` | pass | 1000 | 0 | 1000 |
| `z80/ba.json` | pass | 1000 | 0 | 1000 |
| `z80/bb.json` | pass | 1000 | 0 | 1000 |
| `z80/bc.json` | pass | 1000 | 0 | 1000 |
| `z80/bd.json` | pass | 1000 | 0 | 1000 |
| `z80/be.json` | pass | 1000 | 0 | 1000 |
| `z80/bf.json` | pass | 1000 | 0 | 1000 |
| `z80/c0.json` | pass | 1000 | 0 | 1000 |
| `z80/c1.json` | pass | 1000 | 0 | 1000 |
| `z80/c2.json` | pass | 1000 | 0 | 1000 |
| `z80/c3.json` | pass | 1000 | 0 | 1000 |
| `z80/c4.json` | pass | 1000 | 0 | 1000 |
| `z80/c5.json` | pass | 1000 | 0 | 1000 |
| `z80/c6.json` | pass | 1000 | 0 | 1000 |
| `z80/c7.json` | pass | 1000 | 0 | 1000 |
| `z80/c8.json` | pass | 1000 | 0 | 1000 |
| `z80/c9.json` | pass | 1000 | 0 | 1000 |
| `z80/ca.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 00.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 01.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 02.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 03.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 04.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 05.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 06.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 07.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 08.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 09.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 0f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 10.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 11.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 12.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 13.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 14.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 15.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 16.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 17.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 18.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 19.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 1f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 20.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 21.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 22.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 23.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 24.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 25.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 26.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 27.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 28.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 29.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 2f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 30.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 31.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 32.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 33.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 34.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 35.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 36.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 37.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 38.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 39.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 3f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 40.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 41.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 42.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 43.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 44.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 45.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 46.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 47.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 48.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 49.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 50.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 51.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 52.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 53.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 54.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 55.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 56.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 57.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 58.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 59.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 60.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 61.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 62.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 63.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 64.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 65.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 66.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 67.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 68.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 69.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 70.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 71.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 72.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 73.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 74.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 75.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 76.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 77.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 78.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 79.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 80.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 81.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 82.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 83.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 84.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 85.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 86.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 87.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 88.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 89.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 8f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 90.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 91.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 92.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 93.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 94.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 95.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 96.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 97.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 98.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 99.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9a.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9b.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9c.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9d.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9e.json` | pass | 1000 | 0 | 1000 |
| `z80/cb 9f.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb a9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb aa.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ab.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ac.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ad.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ae.json` | pass | 1000 | 0 | 1000 |
| `z80/cb af.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb b9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ba.json` | pass | 1000 | 0 | 1000 |
| `z80/cb bb.json` | pass | 1000 | 0 | 1000 |
| `z80/cb bc.json` | pass | 1000 | 0 | 1000 |
| `z80/cb bd.json` | pass | 1000 | 0 | 1000 |
| `z80/cb be.json` | pass | 1000 | 0 | 1000 |
| `z80/cb bf.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb c9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ca.json` | pass | 1000 | 0 | 1000 |
| `z80/cb cb.json` | pass | 1000 | 0 | 1000 |
| `z80/cb cc.json` | pass | 1000 | 0 | 1000 |
| `z80/cb cd.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ce.json` | pass | 1000 | 0 | 1000 |
| `z80/cb cf.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb d9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb da.json` | pass | 1000 | 0 | 1000 |
| `z80/cb db.json` | pass | 1000 | 0 | 1000 |
| `z80/cb dc.json` | pass | 1000 | 0 | 1000 |
| `z80/cb dd.json` | pass | 1000 | 0 | 1000 |
| `z80/cb de.json` | pass | 1000 | 0 | 1000 |
| `z80/cb df.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb e9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ea.json` | pass | 1000 | 0 | 1000 |
| `z80/cb eb.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ec.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ed.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ee.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ef.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f0.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f1.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f2.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f3.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f4.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f5.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f6.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f7.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f8.json` | pass | 1000 | 0 | 1000 |
| `z80/cb f9.json` | pass | 1000 | 0 | 1000 |
| `z80/cb fa.json` | pass | 1000 | 0 | 1000 |
| `z80/cb fb.json` | pass | 1000 | 0 | 1000 |
| `z80/cb fc.json` | pass | 1000 | 0 | 1000 |
| `z80/cb fd.json` | pass | 1000 | 0 | 1000 |
| `z80/cb fe.json` | pass | 1000 | 0 | 1000 |
| `z80/cb ff.json` | pass | 1000 | 0 | 1000 |
| `z80/cc.json` | pass | 1000 | 0 | 1000 |
| `z80/cd.json` | pass | 1000 | 0 | 1000 |
| `z80/ce.json` | pass | 1000 | 0 | 1000 |
| `z80/cf.json` | pass | 1000 | 0 | 1000 |
| `z80/d0.json` | pass | 1000 | 0 | 1000 |
| `z80/d1.json` | pass | 1000 | 0 | 1000 |
| `z80/d2.json` | pass | 1000 | 0 | 1000 |
| `z80/d3.json` | pass | 1000 | 0 | 1000 |
| `z80/d4.json` | pass | 1000 | 0 | 1000 |
| `z80/d5.json` | pass | 1000 | 0 | 1000 |
| `z80/d6.json` | pass | 1000 | 0 | 1000 |
| `z80/d7.json` | pass | 1000 | 0 | 1000 |
| `z80/d8.json` | pass | 1000 | 0 | 1000 |
| `z80/d9.json` | pass | 1000 | 0 | 1000 |
| `z80/da.json` | pass | 1000 | 0 | 1000 |
| `z80/db.json` | pass | 1000 | 0 | 1000 |
| `z80/dc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 00.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 01.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 02.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 03.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 04.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 05.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 06.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 07.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 08.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 09.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 0f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 10.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 11.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 12.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 13.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 14.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 15.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 16.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 17.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 18.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 19.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 1f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 20.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 21.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 22.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 23.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 24.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 25.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 26.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 27.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 28.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 29.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 2f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 30.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 31.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 32.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 33.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 34.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 35.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 36.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 37.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 38.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 39.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 3f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 40.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 41.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 42.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 43.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 44.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 45.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 46.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 47.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 48.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 49.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 50.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 51.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 52.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 53.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 54.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 55.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 56.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 57.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 58.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 59.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 60.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 61.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 62.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 63.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 64.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 65.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 66.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 67.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 68.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 69.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 70.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 71.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 72.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 73.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 74.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 75.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 76.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 77.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 78.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 79.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 80.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 81.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 82.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 83.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 84.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 85.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 86.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 87.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 88.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 89.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 8f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 90.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 91.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 92.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 93.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 94.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 95.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 96.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 97.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 98.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 99.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd 9f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd a9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd aa.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ab.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ac.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ad.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ae.json` | pass | 1000 | 0 | 1000 |
| `z80/dd af.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd b9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ba.json` | pass | 1000 | 0 | 1000 |
| `z80/dd bb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd bc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd bd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd be.json` | pass | 1000 | 0 | 1000 |
| `z80/dd bf.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd c9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ca.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 00.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 01.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 02.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 03.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 04.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 05.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 06.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 07.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 08.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 09.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 0f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 10.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 11.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 12.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 13.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 14.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 15.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 16.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 17.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 18.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 19.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 1f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 20.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 21.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 22.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 23.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 24.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 25.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 26.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 27.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 28.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 29.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 2f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 30.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 31.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 32.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 33.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 34.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 35.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 36.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 37.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 38.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 39.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 3f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 40.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 41.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 42.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 43.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 44.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 45.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 46.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 47.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 48.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 49.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 50.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 51.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 52.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 53.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 54.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 55.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 56.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 57.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 58.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 59.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 60.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 61.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 62.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 63.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 64.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 65.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 66.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 67.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 68.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 69.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 70.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 71.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 72.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 73.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 74.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 75.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 76.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 77.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 78.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 79.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 80.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 81.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 82.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 83.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 84.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 85.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 86.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 87.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 88.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 89.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 8f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 90.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 91.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 92.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 93.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 94.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 95.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 96.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 97.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 98.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 99.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9a.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9b.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9c.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9d.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9e.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ 9f.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ a9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ aa.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ab.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ac.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ad.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ae.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ af.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ b9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ba.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ bb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ bc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ bd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ be.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ bf.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ c9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ca.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ cb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ cc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ cd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ce.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ cf.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ d9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ da.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ db.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ dc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ dd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ de.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ df.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ e9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ea.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ eb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ec.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ed.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ee.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ef.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ f9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ fa.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ fb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ fc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ fd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ fe.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cb __ ff.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cd.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ce.json` | pass | 1000 | 0 | 1000 |
| `z80/dd cf.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd d9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd da.json` | pass | 1000 | 0 | 1000 |
| `z80/dd db.json` | pass | 1000 | 0 | 1000 |
| `z80/dd dc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd de.json` | pass | 1000 | 0 | 1000 |
| `z80/dd df.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd e9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ea.json` | pass | 1000 | 0 | 1000 |
| `z80/dd eb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ec.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ee.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ef.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f0.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f1.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f2.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f3.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f4.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f5.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f6.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f7.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f8.json` | pass | 1000 | 0 | 1000 |
| `z80/dd f9.json` | pass | 1000 | 0 | 1000 |
| `z80/dd fa.json` | pass | 1000 | 0 | 1000 |
| `z80/dd fb.json` | pass | 1000 | 0 | 1000 |
| `z80/dd fc.json` | pass | 1000 | 0 | 1000 |
| `z80/dd fe.json` | pass | 1000 | 0 | 1000 |
| `z80/dd ff.json` | pass | 1000 | 0 | 1000 |
| `z80/de.json` | pass | 1000 | 0 | 1000 |
| `z80/df.json` | pass | 1000 | 0 | 1000 |
| `z80/e0.json` | pass | 1000 | 0 | 1000 |
| `z80/e1.json` | pass | 1000 | 0 | 1000 |
| `z80/e2.json` | pass | 1000 | 0 | 1000 |
| `z80/e3.json` | pass | 1000 | 0 | 1000 |
| `z80/e4.json` | pass | 1000 | 0 | 1000 |
| `z80/e5.json` | pass | 1000 | 0 | 1000 |
| `z80/e6.json` | pass | 1000 | 0 | 1000 |
| `z80/e7.json` | pass | 1000 | 0 | 1000 |
| `z80/e8.json` | pass | 1000 | 0 | 1000 |
| `z80/e9.json` | pass | 1000 | 0 | 1000 |
| `z80/ea.json` | pass | 1000 | 0 | 1000 |
| `z80/eb.json` | pass | 1000 | 0 | 1000 |
| `z80/ec.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 40.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 41.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 42.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 43.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 44.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 45.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 46.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 47.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 48.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 49.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 50.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 51.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 52.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 53.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 54.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 55.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 56.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 57.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 58.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 59.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 60.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 61.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 62.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 63.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 64.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 65.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 66.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 67.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 68.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 69.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 70.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 71.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 72.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 73.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 74.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 75.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 76.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 77.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 78.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 79.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/ed 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a0.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a1.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a2.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a3.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a8.json` | pass | 1000 | 0 | 1000 |
| `z80/ed a9.json` | pass | 1000 | 0 | 1000 |
| `z80/ed aa.json` | pass | 1000 | 0 | 1000 |
| `z80/ed ab.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b0.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b1.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b2.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b3.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b8.json` | pass | 1000 | 0 | 1000 |
| `z80/ed b9.json` | pass | 1000 | 0 | 1000 |
| `z80/ed ba.json` | pass | 1000 | 0 | 1000 |
| `z80/ed bb.json` | pass | 1000 | 0 | 1000 |
| `z80/ee.json` | pass | 1000 | 0 | 1000 |
| `z80/ef.json` | pass | 1000 | 0 | 1000 |
| `z80/f0.json` | pass | 1000 | 0 | 1000 |
| `z80/f1.json` | pass | 1000 | 0 | 1000 |
| `z80/f2.json` | pass | 1000 | 0 | 1000 |
| `z80/f3.json` | pass | 1000 | 0 | 1000 |
| `z80/f4.json` | pass | 1000 | 0 | 1000 |
| `z80/f5.json` | pass | 1000 | 0 | 1000 |
| `z80/f6.json` | pass | 1000 | 0 | 1000 |
| `z80/f7.json` | pass | 1000 | 0 | 1000 |
| `z80/f8.json` | pass | 1000 | 0 | 1000 |
| `z80/f9.json` | pass | 1000 | 0 | 1000 |
| `z80/fa.json` | pass | 1000 | 0 | 1000 |
| `z80/fb.json` | pass | 1000 | 0 | 1000 |
| `z80/fc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 00.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 01.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 02.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 03.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 04.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 05.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 06.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 07.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 08.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 09.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 0f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 10.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 11.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 12.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 13.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 14.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 15.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 16.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 17.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 18.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 19.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 1f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 20.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 21.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 22.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 23.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 24.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 25.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 26.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 27.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 28.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 29.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 2f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 30.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 31.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 32.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 33.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 34.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 35.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 36.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 37.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 38.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 39.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 3f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 40.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 41.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 42.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 43.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 44.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 45.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 46.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 47.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 48.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 49.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 50.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 51.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 52.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 53.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 54.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 55.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 56.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 57.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 58.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 59.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 60.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 61.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 62.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 63.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 64.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 65.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 66.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 67.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 68.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 69.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 70.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 71.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 72.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 73.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 74.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 75.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 76.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 77.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 78.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 79.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 80.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 81.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 82.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 83.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 84.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 85.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 86.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 87.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 88.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 89.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 8f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 90.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 91.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 92.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 93.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 94.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 95.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 96.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 97.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 98.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 99.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd 9f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd a9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd aa.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ab.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ac.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ad.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ae.json` | pass | 1000 | 0 | 1000 |
| `z80/fd af.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd b9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ba.json` | pass | 1000 | 0 | 1000 |
| `z80/fd bb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd bc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd bd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd be.json` | pass | 1000 | 0 | 1000 |
| `z80/fd bf.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd c9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ca.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 00.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 01.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 02.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 03.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 04.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 05.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 06.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 07.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 08.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 09.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 0f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 10.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 11.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 12.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 13.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 14.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 15.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 16.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 17.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 18.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 19.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 1f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 20.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 21.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 22.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 23.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 24.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 25.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 26.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 27.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 28.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 29.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 2f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 30.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 31.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 32.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 33.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 34.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 35.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 36.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 37.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 38.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 39.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 3f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 40.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 41.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 42.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 43.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 44.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 45.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 46.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 47.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 48.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 49.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 4f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 50.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 51.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 52.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 53.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 54.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 55.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 56.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 57.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 58.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 59.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 5f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 60.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 61.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 62.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 63.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 64.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 65.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 66.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 67.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 68.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 69.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 6f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 70.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 71.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 72.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 73.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 74.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 75.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 76.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 77.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 78.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 79.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 7f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 80.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 81.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 82.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 83.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 84.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 85.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 86.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 87.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 88.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 89.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 8f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 90.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 91.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 92.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 93.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 94.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 95.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 96.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 97.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 98.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 99.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9a.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9b.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9c.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9d.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9e.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ 9f.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ a9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ aa.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ab.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ac.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ad.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ae.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ af.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ b9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ba.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ bb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ bc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ bd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ be.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ bf.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ c9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ca.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ cb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ cc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ cd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ce.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ cf.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ d9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ da.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ db.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ dc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ dd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ de.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ df.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ e9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ea.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ eb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ec.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ed.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ee.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ef.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ f9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ fa.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ fb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ fc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ fd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ fe.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cb __ ff.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cd.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ce.json` | pass | 1000 | 0 | 1000 |
| `z80/fd cf.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd d9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd da.json` | pass | 1000 | 0 | 1000 |
| `z80/fd db.json` | pass | 1000 | 0 | 1000 |
| `z80/fd dc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd de.json` | pass | 1000 | 0 | 1000 |
| `z80/fd df.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd e9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ea.json` | pass | 1000 | 0 | 1000 |
| `z80/fd eb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ec.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ee.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ef.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f0.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f1.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f2.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f3.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f4.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f5.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f6.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f7.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f8.json` | pass | 1000 | 0 | 1000 |
| `z80/fd f9.json` | pass | 1000 | 0 | 1000 |
| `z80/fd fa.json` | pass | 1000 | 0 | 1000 |
| `z80/fd fb.json` | pass | 1000 | 0 | 1000 |
| `z80/fd fc.json` | pass | 1000 | 0 | 1000 |
| `z80/fd fe.json` | pass | 1000 | 0 | 1000 |
| `z80/fd ff.json` | pass | 1000 | 0 | 1000 |
| `z80/fe.json` | pass | 1000 | 0 | 1000 |
| `z80/ff.json` | pass | 1000 | 0 | 1000 |

### ZEXDOC and ZEXALL

| File | Status | Groups OK | Groups fail |
| --- | --- | ---: | ---: |
| `zexall/zexdoc.com` | pass | 67 | 0 |
| `zexall/zexall.com` | pass | 67 | 0 |


## Phase 7 release checks

### MCP screenshots

- `vdpfifotesting`: pass (pixel-diff 0/71680)
- `spritemaskingtestrom`: pass (pixel-diff 0/57344)
- `dma_speed_test_v2`: pass (pixel-diff 0/71680)
- `misc_test_v2`: pass (pixel-diff 0/71680)
- `test_cpu_speed_v10`: pass (pixel-diff 0/71680)
- `test_inst_speed`: pass (pixel-diff 0/71680)
- `softchecker`: pass (pixel-diff 0/71680)
- `testcard`: pass (pixel-diff 0/71680)
- `inputtest`: pass (pixel-diff 0/71680)
- `inputtest_3b_combo`: pass (pixel-diff 0/71680)
- `inputtest_6b_xyz`: pass (pixel-diff 0/71680)
- `inputtest_6b_all`: pass (pixel-diff 0/71680)
- `overscan`: pass (pixel-diff 0/71680)

### SDL3 present

- `vdpfifotesting`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `spritemaskingtestrom`: pass (pixel-diff 0/57344) — pixel-diff 0/57344 window-diff 0/691200
- `dma_speed_test_v2`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `misc_test_v2`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `test_cpu_speed_v10`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `test_inst_speed`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `softchecker`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `testcard`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `inputtest`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `inputtest_3b_combo`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `inputtest_6b_xyz`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `inputtest_6b_all`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200
- `overscan`: pass (pixel-diff 0/71680) — pixel-diff 0/71680 window-diff 0/691200

### Determinism and memory

- Repeated headless testcard captures: pass (rgb_identical=True, wav_identical=True)
- 10,000-frame resident memory: pass — rss_warm_kb=73996 rss_late_kb=73996 growth_kb=0 frames=10000 rewind_limit=120

### Local gates

- `./dev check`: pass
- `./dev lint`: pass
- `./dev format`: pass
- `BLOOD_NO_VERDICT_CACHE=1 ./dev test`: pass, 104 executed, 0 failed, 0 skipped
- `./dev build`: pass
- `./dev oracle`: pass
- `./dev conform`: pass, 1747 / 1749 recorded cases passing
- `./build/genesis --version` with `LD_LIBRARY_PATH` unset: pass

### Comparison screenshots

3x nearest-neighbor side-by-side PNGs, genesis.blood on the left and Genesis Plus GX on the right. MCP and SDL3 present captures are compared the same way. SDL3 window captures are the presented desktop framebuffer, and conform fails if that scaled picture differs from the oracle.

- `conformance/reports/screenshots/phase-7/dac_pcm-vs-oracle.png` pixel-diff 0/49152
- `conformance/reports/screenshots/phase-7/dma_speed_test_v2-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/dma_speed_test_v2-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/dma_speed_test_v2-sdl-window.png`
- `conformance/reports/screenshots/phase-7/dma_speed_test_v2-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/fm_tone-vs-oracle.png` pixel-diff 0/49152
- `conformance/reports/screenshots/phase-7/inputtest-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest-sdl-window.png`
- `conformance/reports/screenshots/phase-7/inputtest-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_3b_combo-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_3b_combo-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_3b_combo-sdl-window.png`
- `conformance/reports/screenshots/phase-7/inputtest_3b_combo-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_all-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_all-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_all-sdl-window.png`
- `conformance/reports/screenshots/phase-7/inputtest_6b_all-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_xyz-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_xyz-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/inputtest_6b_xyz-sdl-window.png`
- `conformance/reports/screenshots/phase-7/inputtest_6b_xyz-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/misc_test_v2-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/misc_test_v2-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/misc_test_v2-sdl-window.png`
- `conformance/reports/screenshots/phase-7/misc_test_v2-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/overscan-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/overscan-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/overscan-sdl-window.png`
- `conformance/reports/screenshots/phase-7/overscan-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/psg_tone-vs-oracle.png` pixel-diff 0/49152
- `conformance/reports/screenshots/phase-7/softchecker-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/softchecker-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/softchecker-sdl-window.png`
- `conformance/reports/screenshots/phase-7/softchecker-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/spritemaskingtestrom-mcp-vs-oracle.png` pixel-diff 0/57344
- `conformance/reports/screenshots/phase-7/spritemaskingtestrom-sdl-present-vs-oracle.png` pixel-diff 0/57344
- `conformance/reports/screenshots/phase-7/spritemaskingtestrom-sdl-window.png`
- `conformance/reports/screenshots/phase-7/spritemaskingtestrom-vs-oracle.png` pixel-diff 0/57344
- `conformance/reports/screenshots/phase-7/test_cpu_speed_v10-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/test_cpu_speed_v10-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/test_cpu_speed_v10-sdl-window.png`
- `conformance/reports/screenshots/phase-7/test_cpu_speed_v10-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/test_inst_speed-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/test_inst_speed-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/test_inst_speed-sdl-window.png`
- `conformance/reports/screenshots/phase-7/test_inst_speed-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/testcard-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/testcard-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/testcard-sdl-window.png`
- `conformance/reports/screenshots/phase-7/testcard-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/vdpfifotesting-mcp-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/vdpfifotesting-sdl-present-vs-oracle.png` pixel-diff 0/71680
- `conformance/reports/screenshots/phase-7/vdpfifotesting-sdl-window.png`
- `conformance/reports/screenshots/phase-7/vdpfifotesting-vs-oracle.png` pixel-diff 0/71680

## Final validation checklist

- [x] Blood 0.0.23 is pinned in `package.blood`, and `./dev check`, `./dev test`, `./dev lint`, and `./dev format` are clean. Result: pass. `package.blood` pins toolchain `0.0.23`. Gates: check pass, lint pass (advice only for large Copy structs), format pass, `BLOOD_NO_VERDICT_CACHE=1 ./dev test` 104/104.
- [x] The Genesis Plus GX oracle (commit `5d0164bc3f6795c84bc1f0035554743d14604acc`) builds from the verified source archive and passes 100% self-comparison on framebuffers and audio. Result: pass. Oracle self-comparison 13/13 identical.
- [x] Every manifest entry is fetched or built and matches its recorded SHA-256, and neither Genesis Plus GX source nor unredistributed ROM binaries are committed. Result: pass. `./dev oracle` reported `fetch: all manifest files verified`. `.gitignore` excludes oracle source and `conformance/roms/`.
- [x] All 125 verified `SingleStepTests/m68000` instruction files pass 100% (`TAS` and `TRAPV` reported separately as documented upstream exceptions, with Genesis `TAS` hardware behavior verified by unit tests). Result: pass. 125/125 verified files; TAS and TRAPV executed separately at 2500/2500.
- [x] All 1,604 `SingleStepTests/z80` instruction files, `ZEXDOC`, and `ZEXALL` pass 100%, and 68k/Z80 `BUSREQ`/`RESET`/bank arbitration passes all unit tests. Result: pass. 1604/1604 files, 1604000/1604000 cases, ZEXDOC/ZEXALL 2/2, unit tests 104/104.
- [x] All seven `md_test/` hardware test ROMs (`vdpfifotesting`, `spritemaskingtestrom`, `dma_speed_test_v2`, `misc_test_v2`, `test_cpu_speed_v10`, `test_inst_speed`, `softchecker`) and the `av-test-roms` Mega Drive suite (`testcard`, `inputtest`, `overscan`) match the Genesis Plus GX oracle framebuffers. Result: pass. 13/13 ROM cases at 0 differing pixels, including all four inputtest scripts.
- [x] 3x-upscaled side-by-side comparison PNGs (`genesis.blood` vs oracle with pixel-diff counts) are generated by `./dev screenshots` and committed for every visual phase. Result: pass. Phase 7 wrote 55 PNGs under `conformance/reports/screenshots/phase-7/`, including inputtest, MCP, and SDL3 present captures, all at 0 differing pixels.
- [x] YM2612 FM/DAC and SN76489 PSG stereo PCM audio captures match the oracle within manifest tolerance and never silently drop audio. Result: pass. 3/3 audio cases.
- [x] Flat ROMs, Sega `0xA130F1` SRAM mapping, SSF2 banking, odd/even/16-bit SRAM, I2C EEPROM, and single-ROM `.zip` archives load cleanly; unsupported formats fail loudly. Result: pass. Earlier cartridge gates remain covered by unit tests and loud CLI errors.
- [x] Battery `.sav` writes are atomic, `.bgen` save states are versioned and round-trip deterministically, and rewind is bounded. Result: pass. Phase 6 save-state and rewind tests remain in the 104-test suite.
- [x] The SDL3 3.4.22 front end supports resizing, fullscreen, integer and aspect scaling, drag-and-drop, the Open dialog, 3-button/6-button keyboard and gamepad input via `controls.json`, and a bounded audio queue. Result: pass. Linked SDL is 3.4.22 (`sdl=3004022`). Present captures are renderer readbacks and match the oracle for every visual ROM. Window captures match the integer 4:3 scaled oracle picture, including letterboxing. Audio queue limit is 44100 bytes. Live unit tests open a window, present a checkerboard, resize, toggle fullscreen, and keep the audio queue bounded. `controls.json` remaps keyboard and gamepad buttons.
- [x] The MCP server exposes load, reset, step, input, memory, screenshot, audio capture, and save-state tools, and repeated headless runs are byte-deterministic with stable resident memory. Result: pass. All nine tools are listed. A live unit test loads a ROM and exercises step, screenshot, memory, input, audio, state, and reset. MCP screenshots match the oracle at 0 differing pixels. Repeated testcard RGB and WAV captures are byte-identical. A 10,000-frame run with rewind stayed at 73996 KB RSS from the warm sample through the late sample.
- [x] The code contains no stubs, placeholders, or skipped tests, and unimplemented behavior fails loudly. Result: pass. Search of delivered sources found no TODO/FIXME/stub/placeholder markers. Unsupported ROMs, archives, and save-state versions still exit with explicit errors. Unit tests reported 0 skipped.
- [x] Each phase scoreboard `conformance/reports/phase-N.md` is committed, and the README documents how to build, run, and validate `genesis`. Result: pass. Phase 0 through Phase 6 reports remain committed; this file is the Phase 7 scoreboard. README documents Blood 0.0.23, `./build/genesis` desktop/headless/MCP launch without `LD_LIBRARY_PATH`, `./dev oracle`, `./dev conform`, and `./dev screenshots`.
