# Phase 0 scoreboard

Phase 0 builds the validation system before emulator execution exists.
The `genesis` binary reports its version and exits nonzero with
`emulator not implemented yet` for any ROM, so the baseline is honestly zero.

- Passing conformance cases: **0** / 1743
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
- CPU suite files: 1733 recorded, 0 passing
- Documented upstream suite exceptions (run and reported separately): `m68000/TAS.json.bin`, `m68000/TRAPV.json.bin`

### ROM cases

- `vdpfifotesting`: fail — genesis: emulator not implemented yet
- `spritemaskingtestrom`: fail — genesis: emulator not implemented yet
- `dma_speed_test_v2`: fail — genesis: emulator not implemented yet
- `misc_test_v2`: fail — genesis: emulator not implemented yet
- `test_cpu_speed_v10`: fail — genesis: emulator not implemented yet
- `test_inst_speed`: fail — genesis: emulator not implemented yet
- `softchecker`: fail — genesis: emulator not implemented yet
- `testcard`: fail — genesis: emulator not implemented yet
- `inputtest`: fail — genesis: emulator not implemented yet
- `overscan`: fail — genesis: emulator not implemented yet

### CPU suites

1733 CPU suite files are fetched, checksum-verified, and listed as failing because the emulator is not implemented yet.

