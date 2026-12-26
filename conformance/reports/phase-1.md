# Phase 1 scoreboard

Phase 1 loads cartridges, mappers, and battery persistence.
The 68000 is not implemented yet, so `genesis` loads a ROM and then exits
nonzero with `CPU execution not implemented yet`. Conformance stays at zero.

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

- `vdpfifotesting`: fail — genesis: CPU execution not implemented yet
- `spritemaskingtestrom`: fail — genesis: CPU execution not implemented yet
- `dma_speed_test_v2`: fail — genesis: CPU execution not implemented yet
- `misc_test_v2`: fail — genesis: CPU execution not implemented yet
- `test_cpu_speed_v10`: fail — genesis: CPU execution not implemented yet
- `test_inst_speed`: fail — genesis: CPU execution not implemented yet
- `softchecker`: fail — genesis: CPU execution not implemented yet
- `testcard`: fail — genesis: CPU execution not implemented yet
- `inputtest`: fail — genesis: CPU execution not implemented yet
- `overscan`: fail — genesis: CPU execution not implemented yet

### CPU suites

1733 CPU suite files are fetched, checksum-verified, and listed as failing because the 68000 and Z80 are not implemented yet.

## Local gates

- `./dev check`: pass
- `./dev lint`: pass (`0 lint findings`)
- `./dev format`: pass (`0 lint findings`)
- `BLOOD_NO_VERDICT_CACHE=1 ./dev test`: pass (`listed=0 picked=35 executed=35 passed=35 failed=0 skipped=0 refused=0`)
- `./dev build`: pass (`build/genesis`)
- `./dev oracle`: pass (pinned Genesis Plus GX built; all manifest files verified)
- `./dev conform`: pass (`passing=0 total=1743`; every ROM case loaded, then exited with `CPU execution not implemented yet`)

## Phase 1 validation

- Header parsing extracts console name, domestic and overseas titles, product code, checksum, ROM/RAM bounds, SRAM byte-lane mode, and old-style `J`/`U`/`E` plus new-style hex region codes from synthetic ROMs.
- Unit tests cover flat ROM big-endian byte/word/long reads, `0xA130F1` SRAM enable/lock on ROMs larger than 2 MB, SSF2 bank switching on `0xA130F3`–`0xA130FF`, and odd-byte, even-byte, and 16-bit SRAM.
- Unit tests cover I2C EEPROM START, STOP, device address, ACK, and byte read/write for 7-bit X24C01 and 16-bit 24C64 addressing, plus 24C01/24C02/24C04/24C08/24C16 transactions and Sega cartridge SDA/SCL wiring.
- SRAM and EEPROM writes persist through a temporary file and atomic rename. A unit test that fails before rename leaves an existing `.sav` intact. Reloading a cartridge restores the matching `.sav`.
- A `.zip` with one `.md`, `.bin`, or `.gen` image loads identically to the bare ROM. Zero-ROM archives, multi-ROM archives, and interleaved `.smd` images fail loudly.
- Unsupported 32X, Pico, and SVP cartridges fail loudly.
- No tests were skipped. The 68000 is not implemented, so conformance remains honestly zero.

## Comparison screenshots

3x nearest-neighbor side-by-side PNGs (`genesis.blood` vs Genesis Plus GX, labeled with pixel-diff counts) are under `conformance/reports/screenshots/phase-1/`. The left frame is blank because Phase 1 loads the cartridge and then stops before VDP output.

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

