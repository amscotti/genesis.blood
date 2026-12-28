# genesis.blood Development Plan

*A Sega Genesis / Mega Drive emulator written in Blood*

> Historical plan: Phases 0–7 have shipped (see `RESULTS.md` for the current
> curated status and `conformance/reports/phase-*.md` for per-phase evidence).
> The unchecked boxes below are the original acceptance criteria, kept as the
> spec of record rather than a live checklist.

## Product Idea

genesis.blood is a hardware-accurate emulator of the Sega Genesis / Mega Drive (NTSC and PAL), written in Blood 0.0.23 and shipped as the command-line program `genesis`. It loads cartridge images (`.md`, `.bin`, `.gen`, and `.zip` archives that contain one of those), runs the Motorola 68000 main CPU alongside the Zilog Z80 sound coprocessor with real bus arbitration, the YM7101 Video Display Processor (VDP), the Yamaha YM2612 6-channel FM/DAC synthesizer, the Texas Instruments SN76489 Programmable Sound Generator (PSG), cartridge mappers and battery-backed storage, and 3-button and 6-button joypads, and presents the picture and stereo sound through an SDL3 desktop window. The same core also runs headless, and a Model Context Protocol (MCP) server lets an AI client observe and control that headless machine: load a ROM, step frames or instructions, press buttons, read memory, capture screenshots and audio, and save or restore state.

Correctness is defined by hardware behavior as captured by the public 68000, Z80, and Mega Drive hardware test suites, and by pixel- and sample-level agreement with a pinned reference emulator. The validation system is built and proven against that reference before any emulator code is written. Every later feature is added together with the tests and visual comparison artifacts that show it matches the hardware suites and the reference.

## PM-Friendly Overview

The project delivers a Sega Genesis / Mega Drive emulator that a person can use as a desktop application, and that an automated client can drive without a window. Work proceeds in eight phases, numbered 0 through 7. Phase 0 builds the validation system: the Blood 0.0.23 toolchain and `./dev` workflow, a pinned headless reference oracle built on Genesis Plus GX, a manifest of CPU test suites and hardware test ROMs fetched and verified by SHA-256, a tiered conformance runner with a scoreboard, a side-by-side 3x-upscaled screenshot comparison pipeline, and a unit-test harness that needs no commercial ROMs. Phases 1 through 7 then implement the machine one layer at a time: cartridges, mappers, and persistence; the Motorola 68000 CPU; the Z80 coprocessor and 68k/Z80 bus arbitration; the YM7101 VDP and DMA engine; the YM2612 FM/DAC and SN76489 PSG audio subsystem; joypads, full-system PAL/NTSC timing, save states, and full conformance; and finally the SDL3 desktop front end, MCP server, determinism, memory-stability, and release checks. Each phase ends at a milestone gate with a committed scoreboard (and side-by-side comparison PNGs for every visual phase), so progress can be reviewed and the project can pause or continue cleanly between phases.

## Software-Engineering Practices

All emulator code is Blood 0.0.23, pinned in `package.blood` (`toolchain: "0.0.23"`) and installed from the verified release archives under `https://github.com/anomalyco/blood/releases/download/v0.0.23`, checked against that release's `SHA256SUMS.txt` (linux-x86_64 `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a`, linux-arm64 `d91624e00ac7560d213b17b6e0e44bd147710971a15a4fbd6985bf6efb506d7e`, macos-arm64 `f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355`). The code uses Blood's strict static typing, algebraic data types, and exhaustive pattern matching for 68000 and Z80 addressing modes, exception vectors, bus-arbitration states, VDP commands and DMA modes, CRAM/VRAM/VSRAM targets, mapper and persistence kinds, FM operator envelopes, and controller types, so invalid hardware states are unrepresentable rather than checked only at runtime. Effects and failures are declared in signatures (`needs { ... }`, `fails { ... }`). Host video, audio, file, clock, gamepad, and save access stay behind Blood host services and are provided only at the desktop, MCP, and test roots. The emulation core itself performs no host I/O, reads no wall clock, and uses no host randomness, so a headless run is fully determined by the ROM, the chosen region/video standard, the initial state, and the input script. Cartridge and save errors are ordinary Blood failure values, never host panics, and open files are released with `defer`/`errdefer`.

Testing has four layers. Blood `test` blocks cover units with hand-built ROM images, synthetic VDP/DMA fixtures, and audio/bus harnesses, and they do not depend on commercial games. Single-instruction JSON/binary CPU suites (`SingleStepTests/m68000` and `SingleStepTests/z80`, plus `ZEXDOC` and `ZEXALL`) verify both processors instruction by instruction before full-system ROMs run. Hardware test ROMs (`vdpfifotesting`, `spritemaskingtestrom`, `dma_speed_test_v2`, `misc_test_v2`, `test_cpu_speed_v10`, `test_inst_speed`, `softchecker`, and the MIT-licensed `av-test-roms` Mega Drive suite) form the full-system conformance layer. The reference oracle is `libretro/Genesis-Plus-GX` pinned at commit `5d0164bc3f6795c84bc1f0035554743d14604acc`, driven by a small headless C libretro host, and it is the authority for framebuffer and audio checkpoints wherever a test ROM reports its result visually or aurally. Every conformance case is first executed on the oracle, and a case counts only after the oracle produces a verified baseline. `blood check`, `blood lint`, and `blood lint --fix` (Blood 0.0.23 has no separate formatter) must be clean. A single `./dev` driver exposes `check`, `build`, `test`, `lint`, `format`, `oracle`, `conform`, and `screenshots` so every check and visual diff runs the same way locally and in CI.

No stubs, placeholders, `TODO`s, or fake passes are allowed in delivered features. A feature that is not implemented yet must fail loudly with a clear "not implemented" error and must show as failing or pending on the scoreboard. It must never silently succeed. Tests are never weakened, skipped, or deleted to make a phase pass. If a test or an oracle expectation turns out to be wrong, it is corrected, re-validated against hardware documentation and the oracle, and the change is recorded in the scoreboard notes.

Work is milestone-gated. Each phase is developed on its own branch and lands through a pull request that includes that phase's scoreboard report and, for every visual phase, its 3x-upscaled side-by-side comparison PNGs. A phase is complete only when its validation criteria and its definition of done are both met. After each gate the repository is in a consistent, buildable, fully tested state, so work can stop there or resume later with the next phase and no rework.

## Architecture and Layout

The `genesis` binary is the desktop emulator and the headless runner. `genesis <rom>` opens the SDL3 window. `genesis --headless <rom>` runs without a window and can write raw RGB888 or PNG framebuffers, side-by-side comparison PNGs, and 44,100 Hz stereo 16-bit PCM WAV captures at specified frame checkpoints. `genesis --mcp` serves the MCP protocol on standard input and output. `genesis --region auto|ntsc-u|ntsc-j|pal` selects the console region and video standard (master clock 53,693,175 Hz for NTSC at ~59.92 Hz / 262 scanlines, 53,203,424 Hz for PAL at ~49.70 Hz / 313 scanlines); when set to `auto`, the region is detected from the cartridge header at `0x01F0`–`0x01FF`, defaulting to `ntsc-u`. `genesis --version` prints the version. Loading a ROM that cannot be read, has an invalid size or archive structure, or uses an unsupported mapper or add-on hardware (such as Sega CD, 32X, SVP, or Pico) exits nonzero with a clear error.

The main CPU is the Motorola 68000 (clocked at master clock ÷ 7: ~7.67 MHz NTSC, ~7.60 MHz PAL), big-endian, with 24-bit external addressing, 32-bit data registers `D0`–`D7`, 32-bit address registers `A0`–`A7` (separate `USP` and `SSP`), status register `SR` (supervisor/user mode, trace, interrupt mask levels 0–7, X/N/Z/V/C flags), and two-word instruction prefetch queue. It implements the full 68000 instruction set and addressing modes, group 0/1/2 exception processing (address error, illegal instruction, privilege violation, Line-A/Line-F, divide-by-zero, `CHK`, `TRAP`, `TRAPV`, trace, and autovectored interrupts), and accurate bus-cycle timing including VDP DMA bus stalls and Z80 bus waits. Unimplemented or illegal opcodes trigger the documented 68000 illegal-instruction exception vector (`0x0010`) rather than being silently ignored.

The sound coprocessor is the Zilog Z80 (clocked at master clock ÷ 15: ~3.58 MHz NTSC, ~3.55 MHz PAL) with its own 8 KB SRAM (`0x0000`–`0x1FFF`, mirrored at `0x2000`–`0x3FFF`), YM2612 access (`0x4000`–`0x4003`), PSG access (`0x7F11`), and 9-bit serial bank register (`0x6000`–`0x60FF`) mapping a 32 KB window (`0x8000`–`0xFFFF`) into the 68000's 24-bit address space. The 68000 controls the Z80 through `BUSREQ` (`0xA11100`) and `RESET` (`0xA11200`), with accurate bus-grant handshaking, 68000 access to the `0xA00000`–`0xA0FFFF` Z80 window only when the Z80 bus is granted and not held in reset, and VBlank interrupt assertion on the Z80.

The memory bus maps the cartridge ROM/RAM (`0x000000`–`0x3FFFFF`), Z80 address window (`0xA00000`–`0xA0FFFF`), I/O and version registers (`0xA10000`–`0xA1001F`), Z80 `BUSREQ`/`RESET` (`0xA11100`–`0xA11200`), TMSS register (`0xA14000`, acknowledged cleanly without requiring a proprietary Sega TMSS ROM), mapper registers (`0xA130F0`–`0xA130FF`), VDP ports (`0xC00000`–`0xC0001F`), and 64 KB main work RAM (`0xFF0000`–`0xFFFFFF`, mirrored across `0xE00000`–`0xFFFFFF`). The machine boots directly into the cartridge reset vector (initial `SSP` from `0x000000`, initial `PC` from `0x000004`) in the documented post-TMSS hardware state, without requiring any proprietary Sega boot ROM.

Cartridges are parsed from the standard Sega Mega Drive / Genesis header at `0x0100`–`0x01FF` (console name, domestic/overseas titles, product code, checksum, I/O support, ROM/RAM address bounds, SRAM type/byte-lane flags, region codes). Supported cartridge formats are flat ROMs up to 4 MB, Sega SRAM-mapped cartridges (`0xA130F1` lock/bank register for ROMs >2 MB sharing `0x200000`–`0x3FFFFF` with SRAM), Sega SSF2 bankswitching mapper (`0xA130F3`–`0xA130FF`, up to 32 MB), and serial I2C EEPROM persistence (24C01, 24C02, 24C04, 24C08, 24C16, 24C64) alongside odd-byte, even-byte, and 16-bit battery-backed SRAM. Interleaved `.smd` images are rejected with a clear error message unless explicitly converted; supported inputs are `.md`, `.bin`, `.gen`, and `.zip` archives containing exactly one supported ROM image (zero or multiple images is an error).

The Video Display Processor (YM7101) has 64 KB VRAM, 64×9-bit CRAM (4 palettes of 16 colors, 3 bits per RGB channel), 40×10-bit VSRAM, 24 internal control registers, a 4-word write FIFO, and a DMA engine supporting 68000-to-VRAM/CRAM/VSRAM transfers (with 68k bus stall), VRAM fill, and VRAM copy. It renders H40 (`320×224` NTSC / `320×240` PAL) and H32 (`256×224` NTSC / `256×240` PAL) modes, Plane A, Plane B, the Window plane (horizontal and vertical split), up to 80 sprites (64 in H32) of sizes 1×1 through 4×4 tiles with hardware per-scanline sprite and pixel limits (20 sprites / 320 pixels in H40; 16 sprites / 256 pixels in H32) and sprite-0 masking, full/cell/line horizontal scrolling and full/2-cell vertical scrolling, per-tile priority, shadow/highlight mode, interlace mode 2 (double-resolution tiles), HV counter reads, and H-Blank (level 4) and V-Blank (level 6) interrupts. CRAM 3-bit channels expand through the canonical hardware intensity levels (normal, shadow, and highlight) to RGB888, matching the oracle's pixel expansion without display-filter distortion.

The audio subsystem runs in pure Blood integer DSP and pairs two chips: the Yamaha YM2612 (6 FM channels, 4 operators each, 8 algorithms, feedback, phase generator with detune/multiple, ADSR envelope generator with SSG-EG, LFO AM/PM, Channel 3 special per-operator frequency mode, Channel 6 8-bit PCM DAC mode, Timers A and B with status/busy flags, and stereo L/R panning) and the Texas Instruments SN76489 PSG (3 square-wave tone channels plus 1 white/periodic noise LFSR channel with 4-bit logarithmic attenuation). Both chips are mixed and resampled cleanly to 44,100 Hz stereo 16-bit PCM into a bounded buffer that headless capture and the SDL3 front end drain.

Input supports two controller ports with standard 3-button and 6-button Mega Drive joypads, modeling the `TH` select-line state machine and the 6-button counter timeout so games and test ROMs correctly detect 3-button vs 6-button pads and read `X`, `Y`, `Z`, and `Mode`.

Battery-backed SRAM and EEPROM data are written to a `.sav` file beside the ROM by writing a temporary file and atomically renaming it into place, so a crash cannot leave a truncated save. Save states use a versioned `.bgen` container that records the format version, region, and full machine state (68000, Z80, bus arbitration, mapper/SRAM/EEPROM, VDP/VRAM/CRAM/VSRAM/FIFO/DMA, YM2612, PSG, and joypads), rejecting unknown versions with a clear error. Rewind keeps a bounded ring buffer of recent states. The SDL3 front end, built against SDL 3.4.22 from `https://github.com/libsdl-org/SDL/releases/download/release-3.4.22/SDL3-3.4.22.tar.gz` (SHA-256 `60311d7eb782ba4db8dcf29c01c25e04071973a464a31dd96016dcdbe3ec9427`), provides a resizable window, fullscreen, integer and aspect-preserving scaling (correcting for 4:3 DAR or square-pixel 1:1 mode), drag-and-drop and an Open dialog for ROMs, keyboard and gamepad support, remapping through `controls.json`, and a bounded audio queue that does not grow without limit. The MCP server exposes tools (`genesis_load`, `genesis_reset`, `genesis_step`, `genesis_input`, `genesis_read_memory`, `genesis_write_memory`, `genesis_screenshot`, `genesis_audio_capture`, `genesis_state`) for loading a ROM, resetting, stepping frames or instructions, setting controller inputs, inspecting memory, capturing PNG screenshots and WAV audio, and saving or loading state. Identical inputs produce identical framebuffers and audio.

The repository layout is:

- `src/` — the emulator core (`m68k`, `z80`, `bus`, `cartridge`, `vdp`, `ym2612`, `psg`, `audio`, `io`), save and state handling, the SDL3 front end, the MCP server, and the `genesis` entry point.
- `tests/` — ROM-free Blood unit tests and synthetic ROM/VDP/bus/audio fixtures built by the tests themselves.
- `conformance/manifest.toml` — every pinned CPU test suite, hardware test ROM, region, result protocol, checkpoint frame, tier, and SHA-256.
- `conformance/roms/` — fetched test suites and hardware test ROMs, verified by checksum. Suites whose license permits redistribution (MIT) may be cached or fetched; unredistributed or non-commercial archives are fetched into this directory and never committed.
- `conformance/oracle/` — the pinned Genesis Plus GX build script and the headless C libretro oracle driver.
- `conformance/runner/` — the conformance runner, 3x-upscaled side-by-side PNG diff renderer, and scoreboard writer.
- `conformance/reports/` — `phase-N.md`, `phase-N.json`, and `screenshots/phase-N/*.png` side-by-side comparison artifacts.
- `dev`, `tools/install-blood.sh`, `package.blood` — the Blood 0.0.23 workflow.

The reference oracle is `libretro/Genesis-Plus-GX`, built from source at commit `5d0164bc3f6795c84bc1f0035554743d14604acc` (source archive SHA-256 `d8999bce1aee68488f95e02e21b2000406cc91611768c93c84a4aa9925e78b90`) via `Makefile.libretro` (`FRONTEND_SUPPORTS_RGB565=1`, `HAVE_CHD=0`, `HAVE_CDROM=0`). Genesis Plus GX carries a BSD-like non-commercial license (`LICENSE.txt`), so its source is fetched and verified by SHA-256 at build time and is never committed. A small headless C driver (`conformance/oracle/gpgx_oracle.c`) dynamically loads `genesis_plus_gx_libretro.so`, wires `retro_set_video_refresh` and `retro_set_audio_sample_batch`, selects NTSC or PAL with overscan and NTSC composite filtering disabled, injects scripted 3-button or 6-button joypad inputs per frame, expands the core's RGB565 framebuffers to canonical RGB888, and writes raw RGB888/PNG framebuffers and 44,100 Hz stereo 16-bit PCM WAV captures at manifest checkpoints.

Every visual conformance run and `./dev screenshots` produces 3x-upscaled side-by-side comparison PNGs (left: `genesis.blood`, right: Genesis Plus GX oracle, with an optional diff panel and a header banner showing ROM name, checkpoint frame, resolution, and exact pixel-diff count out of total pixels) saved under `conformance/reports/screenshots/phase-N/`, so visual progress and regressions are immediately inspectable at every milestone gate.

The pinned conformance inputs are:

| Input | Source | Pin | SHA-256 | License |
| --- | --- | --- | --- | --- |
| Genesis Plus GX (Reference Oracle) | `https://github.com/libretro/Genesis-Plus-GX/archive/5d0164bc3f6795c84bc1f0035554743d14604acc.tar.gz` | commit `5d0164bc3f6795c84bc1f0035554743d14604acc` | archive `d8999bce1aee68488f95e02e21b2000406cc91611768c93c84a4aa9925e78b90` | Non-commercial BSD-like (`LICENSE.txt`). Fetch and verify; do not commit source. |
| SingleStepTests/m68000 | `https://github.com/SingleStepTests/m68000` | commit `64b253116a3de04aaac4346c43680960dc9b67e5` (127 `v1/*.json.bin` instruction files; `TAS` and `TRAPV` recorded as documented upstream suite exceptions) | verified per-file SHA-256 in `conformance/manifest.toml` at commit `64b253116a3de04aaac4346c43680960dc9b67e5` | MIT (fetch and verify; do not commit bulk binary test files) |
| SingleStepTests/z80 | `https://github.com/SingleStepTests/z80` | commit `ebe1875d48f374bcfd4b505d8eb8ee751568b5f7` (1,604 `v1/*.json` instruction files, 1,000 cases each) | verified per-file SHA-256 in `conformance/manifest.toml` at commit `ebe1875d48f374bcfd4b505d8eb8ee751568b5f7` | MIT (fetch and verify; do not commit bulk JSON test files) |
| ZEXDOC & ZEXALL | `https://github.com/agn453/ZEXALL/archive/8f71d418bae69a476a5a0e5c6e122c8801b8d9f4.tar.gz` | commit `8f71d418bae69a476a5a0e5c6e122c8801b8d9f4` (`zexdoc.com`, `zexall.com`) | archive `8a38d9885d343d4191af9609c9ccb31ae1a85e569e4c1918dabc778d3c005d07`; `zexdoc.com` `34923a7ed82285d3038b2d54bd64899e12173eebb61f9d07b4fc72e78af2ae8f`; `zexall.com` `6e2da55147a04f28d303d5da6a1e6b771557ac244653590a0f24a2d39c8537e8` | GPL-2.0 (fetch and verify; do not commit binaries) |
| Mega Drive Hardware Test ROMs (`md_test/`) | `https://github.com/FitzRoyX/emulator-test-roms` at commit `79a81af8084217c9c311e647faffc58a8d4e68d1` | `nemesis^vdpfifotesting.md`, `nemesis^spritemaskingtestrom.md`, `(!)ti_^dma_speed_test_v2.md`, `(!)ti_^misc_test_v2.md`, `(!)ti_^test_cpu_speed_v10.md`, `(!)ti_^test_inst_speed.md`, `papi^softchecker.md` (`testpico.md` excluded as Sega Pico) | `nemesis^vdpfifotesting.md` `8b0ed3944893d679cdb625d6c6fee57f6e07cb117136cc1c212bcc9793bcfefa`; `nemesis^spritemaskingtestrom.md` `1331819ef3ed07c6a4512a8970a4d3488f2c0af6daaf382e2b6c0b0b29dc967d`; `(!)ti_^dma_speed_test_v2.md` `22aad6858c06af91a0181f9b245b38506e5aa4092ec98220bb6bdd7101dd3337`; `(!)ti_^misc_test_v2.md` `d1c9971b31425ca8257b0431f4d88556ce4fd391fb648a6feb2f6c99f38283b4`; `(!)ti_^test_cpu_speed_v10.md` `6c896e0f1b52ce1517fb337ccc2e5bdfef8b33e1e64895f7a1770185e222875b`; `(!)ti_^test_inst_speed.md` `3669265c468671d04607440459fbc7600be46b6e5b0fd63ac3a74c8b61fa54fa`; `papi^softchecker.md` `aaa841179cf4978bdcb79c7bae0a10790659f2b47f12693111e79cc89bbbfe79` | No license file for `md_test` in mirror. Fetch and verify; do not commit the ROMs. |
| av-test-roms Mega Drive Suite | `https://github.com/stoatworks-labs/av-test-roms/archive/42de55f7a251ee9fcc04759cf9effa747c79f65f.tar.gz` | commit `42de55f7a251ee9fcc04759cf9effa747c79f65f`, `targets/md` (`testcard.bin`, `inputtest.bin`, `overscan.bin`) | archive `4d827506a3b1f895d102a57bf9747e1e62f456ca83fc39ae3224675ed8846d9e` | MIT (build from source with `m68k-elf-gcc` or fetch verified build) |

CPU conformance suites report pass or fail directly by comparing final CPU registers, flags, RAM mutations, and bus-cycle transactions (for `SingleStepTests/m68000` and `SingleStepTests/z80`) or BDOS console output ("OK" for every group in `ZEXDOC` and `ZEXALL`). Hardware test ROMs draw their test tables, status strings, color bars, and sprite patterns on screen, so those cases pass only when the emulator's canonical RGB888 framebuffer matches the Genesis Plus GX oracle framebuffer at the manifest's checkpoint frame (with exact pixel-diff counts recorded and 3x-upscaled side-by-side comparison PNGs emitted). Audio cases compare headless 44,100 Hz stereo PCM captures against the oracle within the manifest's documented tolerance and fail if output is silent when the oracle is active. `SingleStepTests/m68000` documents that `TAS` (5-cycle RMW bus timing) and `TRAPV` are not yet verified upstream; those two files are recorded in the manifest as known suite exceptions, run and reported separately, and never silently skipped.

## Phases

### Phase 0: Repository, Oracle, and Conformance Harness

Phase 0 sets up the repository and builds the complete validation system before any emulator code exists. It creates the Blood 0.0.23 package and the `./dev` driver for `check`, `build`, `test`, `lint`, `format`, `oracle`, `conform`, and `screenshots`. It pins and builds `libretro/Genesis-Plus-GX` from commit `5d0164bc3f6795c84bc1f0035554743d14604acc` along with the headless C libretro oracle driver (`gpgx_oracle`) that dumps canonical RGB888 framebuffers and 44,100 Hz stereo PCM audio at fixed frame checkpoints. It fetches every suite and test ROM in `conformance/manifest.toml`, verifies every SHA-256, builds the `av-test-roms` Mega Drive ROMs if `m68k-elf-gcc` is available (recording their built checksums), proves the oracle by running an oracle self-comparison and capturing baseline reference PNGs, and implements the 3x-upscaled side-by-side PNG comparison renderer. It writes the ROM-free unit-test harness. The `genesis` entry point built in this phase reports its version with `--version` and exits nonzero with a clear "emulator not implemented yet" error for any ROM, so the baseline scoreboard honestly shows zero passing conformance cases.

**Validation Criteria**

- [ ] `package.blood` pins Blood 0.0.23, and `tools/install-blood.sh` installs that version from the verified release archives after checking `SHA256SUMS.txt`.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` run and pass on the initial repository, and CI runs the same commands.
- [ ] `./dev oracle` builds `genesis_plus_gx_libretro.so` from the pinned source archive after verifying SHA-256 `d8999bce1aee68488f95e02e21b2000406cc91611768c93c84a4aa9925e78b90`, and builds the headless C oracle driver (`gpgx_oracle`) emitting canonical RGB888 frames and 44,100 Hz stereo 16-bit PCM WAV captures.
- [ ] `conformance/manifest.toml` lists `SingleStepTests/m68000` (with `TAS` and `TRAPV` recorded as known upstream exceptions), `SingleStepTests/z80`, `ZEXDOC`/`ZEXALL`, all seven `md_test/` hardware test ROMs, and the `av-test-roms` Mega Drive suite, each with source, region, tier, result protocol, checkpoint frame, and SHA-256. Every fetched file matches its recorded checksum.
- [ ] `./dev conform --engine oracle` compares the oracle with itself across all ROM cases and reports 100% identical framebuffers (0 differing pixels) and audio captures.
- [ ] `./dev screenshots --engine oracle` renders 3x-upscaled side-by-side comparison PNGs (with pixel-diff counts) under `conformance/reports/screenshots/phase-0/` proving the visual diff pipeline end to end.
- [ ] The ROM-free unit-test harness runs under `./dev test` and includes at least one passing test that constructs a synthetic Mega Drive ROM header in memory.
- [ ] `./dev conform` against the Phase 0 `genesis` binary writes `conformance/reports/phase-0.md` and `phase-0.json` with zero conformance cases passing, and `genesis` exits nonzero with a clear "not implemented" message for any ROM.
- [ ] No test is skipped or marked passing by a stub, and neither Genesis Plus GX source nor unredistributed ROM binaries are committed.

**Definition of Done**

Phase 0 is done when the repository builds, checks, tests, lints, and formats cleanly with Blood 0.0.23; the pinned Genesis Plus GX oracle is built and passes 100% self-comparison; the manifest accounts for every suite and ROM in the table above with verified checksums; the 3x-upscaled side-by-side screenshot diff pipeline works; the ROM-free unit-test harness runs; and the Phase 0 scoreboard is committed showing the honest zero baseline. The phase ends at milestone gate 0, where the scoreboard and oracle verification are reviewed before Phase 1 starts.

### Phase 1: Cartridge Loader, Mappers, and Persistence

Phase 1 implements ROM loading, header parsing, region detection, cartridge mappers, and atomic battery-backed persistence, before either CPU executes instructions, and verifies them through the bus interface and synthetic images. It parses the standard header at `0x0100`–`0x01FF`, supports flat ROMs up to 4 MB, Sega SRAM-mapped cartridges (`0xA130F1`), the Sega SSF2 bankswitching mapper (`0xA130F3`–`0xA130FF`), odd/even/16-bit battery SRAM, and serial I2C EEPROM (24C01 through 24C64). It loads `.md`, `.bin`, `.gen`, and `.zip` archives containing exactly one supported ROM, and rejects unsupported hardware or malformed inputs loudly.

**Validation Criteria**

- [ ] Header parsing extracts console name, domestic and overseas titles, product code, ROM checksum, ROM/RAM bounds, SRAM byte-lane mode, and region flags (`J`, `U`, `E`, and new-style hex region codes) from synthetic ROMs built by unit tests.
- [ ] Unit tests cover flat ROM reads, big-endian byte/word/long alignment, Sega `0xA130F1` SRAM enable/lock switching on >2 MB ROMs, SSF2 bank switching across `0xA130F3`–`0xA130FF`, and odd-byte, even-byte, and 16-bit SRAM access.
- [ ] Unit tests cover serial I2C EEPROM read/write transactions (START, STOP, device address, ACK, byte read/write) for 7-bit and 16-bit addressing modes.
- [ ] Battery-backed SRAM and EEPROM writes persist to a `.sav` file via temporary file plus atomic rename, and a unit test that fails before rename proves an existing good `.sav` is never truncated.
- [ ] A `.zip` containing one supported `.md`, `.bin`, or `.gen` image loads identically to the bare ROM, while an archive with zero or multiple ROMs, or an interleaved `.smd` image, fails loudly with a clear error.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-1.md` records the results.

**Definition of Done**

Phase 1 is done when cartridges load cleanly from `.md`, `.bin`, `.gen`, and `.zip`, all supported mappers and SRAM/EEPROM persistence modes pass their unit tests with atomic `.sav` writes, unsupported cartridges fail loudly, and the Phase 1 scoreboard is committed. The phase ends at milestone gate 1.

### Phase 2: Motorola 68000 CPU

Phase 2 implements the complete Motorola 68000 CPU in Blood: all instructions, addressing modes, status-register flags (including `X` vs `C` semantics), BCD arithmetic (`ABCD`, `SBCD`, `NBCD`), signed/unsigned multiply and divide (`MULU`, `MULS`, `DIVU`, `DIVS`), bit/shift/rotate operations, `MOVEM`, supervisor/user stack switching, two-word prefetch, full exception and interrupt processing (including address errors on odd word/long accesses, illegal instructions, privilege violations, Line-A/Line-F, and autovectored interrupts), and accurate cycle accounting. The gate is the pinned `SingleStepTests/m68000` suite plus targeted Blood unit tests.

**Validation Criteria**

- [ ] All 125 verified `v1/*.json.bin` instruction files in pinned `SingleStepTests/m68000` pass 100% on final register state (`d0`–`d7`, `a0`–`a6`, `usp`, `ssp`, `sr`, `pc`), RAM mutations, and bus-cycle transactions (including `re`/`we` address-error cycles).
- [ ] `TAS` and `TRAPV` are executed and reported separately in the scoreboard as documented upstream suite exceptions, and unit tests verify real Mega Drive `TAS` behavior (including the Genesis hardware quirk where `TAS` write-back to main RAM is suppressed while flags are still updated) and `TRAPV` exception dispatch.
- [ ] Unit tests verify reset vector loading (`SSP` from `0x000000`, `PC` from `0x000004`), interrupt priority masking (levels 1–7, level-7 NMI edge trigger), trace exception, privilege violation, and illegal-instruction exception vectoring.
- [ ] Illegal opcodes vector cleanly through `0x0010` per the 68000 specification rather than silently acting as NOPs or panicking the host.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-2.md` records the per-instruction `SingleStepTests/m68000` scoreboard.

**Definition of Done**

Phase 2 is done when the 68000 core passes all 125 verified `SingleStepTests/m68000` instruction files with zero register, memory, or cycle mismatches, unit tests confirm Genesis-specific `TAS` and exception semantics, and the Phase 2 scoreboard is committed. The phase ends at milestone gate 2.

### Phase 3: Z80 Coprocessor and 68k/Z80 Bus Arbitration

Phase 3 implements the Zilog Z80 CPU, its 8 KB local RAM, its 9-bit serial bank register (`0x6000`) into the 68000 address space, and the 68000-side `BUSREQ` (`0xA11100`), `RESET` (`0xA11200`), and `0xA00000`–`0xA0FFFF` window arbitration. Both CPUs are coupled on the shared master-clock scheduler (68k at ÷7, Z80 at ÷15). The gate is the pinned `SingleStepTests/z80` suite, `ZEXDOC` and `ZEXALL` on the standalone Z80 harness, and dual-CPU bus-arbitration unit tests.

**Validation Criteria**

- [ ] All 1,604 `v1/*.json` instruction files in pinned `SingleStepTests/z80` pass 100% on final registers (including `wz`, `iff1`, `iff2`, `im`, `r`, and undocumented flag bits 3 and 5), RAM mutations, and per-cycle bus traces.
- [ ] `zexdoc.com` and `zexall.com` both complete with every instruction group reporting `OK` on the standalone Z80 CP/M harness.
- [ ] Unit tests verify 68000 `BUSREQ` assertion/release, `RESET` hold/release, `0xA11100` status bit reading, 68000 byte/word access to Z80 RAM when granted vs ignored/open-bus behavior when not granted, and Z80 9-bit serial bank register shifting into the 68000 ROM space.
- [ ] Master-clock scheduling advances the 68000 (÷7) and Z80 (÷15) deterministically without floating-point drift, and VBlank asserts the Z80 `INT` line for one scanline as on hardware.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-3.md` records the Z80 and bus-arbitration scoreboard.

**Definition of Done**

Phase 3 is done when the Z80 passes 100% of `SingleStepTests/z80`, `ZEXDOC`, and `ZEXALL`, dual-CPU bus arbitration and bank windowing pass all unit tests on the deterministic master-clock scheduler, earlier 68000 gates still pass, and the Phase 3 scoreboard is committed. The phase ends at milestone gate 3.

### Phase 4: VDP (YM7101) Rendering and DMA

Phase 4 implements the YM7101 Video Display Processor: 64 KB VRAM, CRAM, VSRAM, all 24 control registers, command/data port decoding, the 4-word write FIFO, all three DMA modes (68k-to-VDP with bus stall, VRAM fill, VRAM copy), H40 and H32 active display modes, Plane A, Plane B, Window plane, 80-sprite engine with per-line limits and sprite-0 masking, H-scroll and V-scroll modes, shadow/highlight, interlace mode 2, HV counter, and H-Blank/V-Blank interrupts. The gate is pixel-exact headless framebuffer agreement with the Genesis Plus GX oracle on the VDP/DMA/sprite test ROMs, accompanied by 3x-upscaled side-by-side comparison PNGs.

**Validation Criteria**

- [ ] Unit tests cover VDP command-word decoding, auto-increment, 4-word FIFO full/empty status flags, 68k→VRAM/CRAM/VSRAM DMA, VRAM fill, VRAM copy, Window split clipping, sprite overflow/masking, and shadow/highlight color rules.
- [ ] `nemesis^vdpfifotesting.md`, `nemesis^spritemaskingtestrom.md`, `(!)ti_^dma_speed_test_v2.md`, `(!)ti_^misc_test_v2.md`, `(!)ti_^test_cpu_speed_v10.md`, `(!)ti_^test_inst_speed.md`, and `papi^softchecker.md` match the Genesis Plus GX oracle framebuffers at their manifest checkpoints with 0 differing pixels (or any documented hardware-vs-oracle delta explicitly recorded and justified in the manifest).
- [ ] `av-test-roms` `testcard.bin` and `overscan.bin` match the Genesis Plus GX oracle framebuffers at their manifest checkpoints with 0 differing pixels.
- [ ] `./dev screenshots` generates 3x-upscaled side-by-side comparison PNGs (`genesis.blood` vs Genesis Plus GX with pixel-diff counts) under `conformance/reports/screenshots/phase-4/` for every VDP/DMA/sprite test ROM.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-4.md` records the results.

**Definition of Done**

Phase 4 is done when the YM7101 VDP renders all planes, window, sprites, scrolling, shadow/highlight, and DMA modes accurately, all VDP/DMA/sprite/timing hardware test ROMs match the oracle framebuffers, 3x-upscaled side-by-side comparison PNGs are committed, and the Phase 4 scoreboard is committed. The phase ends at milestone gate 4.

### Phase 5: Audio — Yamaha YM2612 FM/DAC and SN76489 PSG

Phase 5 implements the pure-Blood integer DSP audio subsystem: the Yamaha YM2612 (6 FM channels, 4 operators, 8 algorithms, phase/envelope/LFO/SSG-EG generators, Channel 3 special mode, Channel 6 DAC, Timers A and B with status/busy flags, stereo panning, and ladder-effect DAC quantization) and the SN76489 PSG (3 tone channels, 1 noise LFSR channel, logarithmic attenuation), mixed and resampled to 44,100 Hz stereo 16-bit PCM. The gate is register/timer/DSP unit tests plus headless stereo PCM audio comparison against the Genesis Plus GX oracle.

**Validation Criteria**

- [ ] Unit tests cover YM2612 Timer A and Timer B overflow/reload/flag behavior, busy-flag timing, key-on/key-off ADSR envelope transitions, all 8 FM algorithms, Channel 3 per-operator frequency mode, Channel 6 DAC enable/write, L/R panning, and SN76489 tone frequency, noise LFSR (white and periodic), and attenuation table.
- [ ] Both the 68000 (via `0xA04000`–`0xA04003` when Z80 bus is granted, and `0xC00011` for PSG) and the Z80 (via `0x4000`–`0x4003` and `0x7F11`) can drive the YM2612 and PSG cleanly.
- [ ] Headless 44,100 Hz stereo 16-bit PCM audio captures for synthetic FM/DAC/PSG test ROMs and the manifest audio checkpoints match the Genesis Plus GX oracle within the manifest's documented correlation/RMS tolerance, and the gate fails if output is silent when the oracle is active.
- [ ] Audio sample generation stays deterministic across repeated runs and never overflows or drops samples under fixed-frame headless stepping.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-5.md` records the audio scoreboard.

**Definition of Done**

Phase 5 is done when the YM2612 and SN76489 pass all unit tests, headless stereo PCM captures agree with the Genesis Plus GX oracle within tolerance, earlier CPU/VDP conformance gates still pass, and the Phase 5 scoreboard is committed. The phase ends at milestone gate 5.

### Phase 6: Input, Full-System Integration, Save States, and Full Conformance

Phase 6 implements 3-button and 6-button Mega Drive joypads (including the `TH` select-line state machine and 6-button timeout counter), full NTSC and PAL system timing integration, versioned `.bgen` save states, and bounded rewind, then brings the full conformance scoreboard to green. The gate is controller verification on `av-test-roms` `inputtest.bin`, full-system PAL/NTSC checks, save-state/rewind round-trip determinism, and 3x-upscaled side-by-side comparison PNGs for the complete ROM suite.

**Validation Criteria**

- [ ] Unit tests verify 3-button and 6-button joypad `TH` toggling sequences, 6-button signature detection, `X`/`Y`/`Z`/`Mode` reads, timeout reset after ~1.5 ms, and two-player port independence.
- [ ] Scripted input runs on `av-test-roms` `inputtest.bin` match the Genesis Plus GX oracle framebuffer with 0 differing pixels for both 3-button and 6-button button combinations.
- [ ] Region selection (`auto`, `ntsc-u`, `ntsc-j`, `pal`) sets the version register (`0xA10001`) and video timing (262 lines / ~59.92 Hz NTSC vs 313 lines / ~49.70 Hz PAL) accurately.
- [ ] A versioned `.bgen` save state round-trips full machine state (68k, Z80, bus arbitration, mapper/SRAM/EEPROM, VDP, YM2612, PSG, joypads), rejects unknown format versions with a clear error, and continuing after load produces byte-identical frames and audio to an uninterrupted run.
- [ ] Rewind restores an earlier frame from the ring buffer, and the ring buffer stays strictly within its configured memory/frame bound.
- [ ] `./dev conform` reports 100% green across all required CPU and ROM conformance tiers, and `./dev screenshots` saves 3x-upscaled side-by-side comparison PNGs under `conformance/reports/screenshots/phase-6/`.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, and `conformance/reports/phase-6.md` records the full scoreboard.

**Definition of Done**

Phase 6 is done when 3-button and 6-button joypads, NTSC/PAL timing, versioned `.bgen` save states, and bounded rewind all pass their tests, the entire CPU and hardware ROM conformance suite is green against the oracle, side-by-side comparison PNGs are committed, and the Phase 6 scoreboard is committed. The phase ends at milestone gate 6.

### Phase 7: SDL3 Desktop Front End, MCP Server, and Release Validation

Phase 7 implements the shippable SDL3 desktop front end on SDL 3.4.22 and the headless MCP server, then completes determinism, memory-stability, and release validation. The SDL3 front end provides a resizable window, fullscreen, integer and aspect-preserving scaling, drag-and-drop and an Open dialog for ROMs (including `.zip`), keyboard and gamepad input remapped via `controls.json`, and a bounded stereo audio queue. The MCP server (`genesis --mcp`) exposes `genesis_load`, `genesis_reset`, `genesis_step`, `genesis_input`, `genesis_read_memory`, `genesis_write_memory`, `genesis_screenshot`, `genesis_audio_capture`, and `genesis_state`. The emulation core remains completely free of SDL calls.

**Validation Criteria**

- [ ] `genesis <rom>` opens an SDL3 3.4.22 window, displays frames at native NTSC/PAL cadence, resizes cleanly, toggles fullscreen, and supports both integer and aspect-preserving scaling without distortion.
- [ ] ROMs (`.md`, `.bin`, `.gen`, `.zip`) can be opened via drag-and-drop and via the Open dialog; keyboard and SDL3 gamepads map to 3-button and 6-button joypads and can be remapped via `controls.json`.
- [ ] Stereo 44,100 Hz audio plays through SDL3, and the audio queue remains bounded when the window is dragged or stalled.
- [ ] `genesis --mcp` speaks MCP on standard input and output, exposing `genesis_load`, `genesis_reset`, `genesis_step`, `genesis_input`, `genesis_read_memory`, `genesis_write_memory`, `genesis_screenshot`, `genesis_audio_capture`, and `genesis_state`.
- [ ] Screenshots captured through `genesis_screenshot` on the hardware test ROMs match the Genesis Plus GX oracle pixel for pixel, and 3x-upscaled side-by-side comparison PNGs are saved under `conformance/reports/screenshots/phase-7/`.
- [ ] Two headless runs with the same ROM, region, and input script produce byte-identical framebuffers and audio captures, and a long headless run (10,000+ frames) shows stable resident memory with bounded rewind and audio queues.
- [ ] The README documents building with Blood 0.0.23, running desktop, headless, and MCP modes, and running `./dev oracle`, `./dev conform`, and `./dev screenshots`.
- [ ] `./dev check`, `./dev test`, `./dev lint`, and `./dev format` pass, all earlier conformance gates stay green, `conformance/reports/phase-7.md` records the final scoreboard, and the delivered code contains no stubs.

**Definition of Done**

Phase 7 is done when both the SDL3 desktop front end and the MCP server are fully functional and tested, MCP screenshots match the oracle pixel for pixel, determinism and long-run memory stability are verified, the final conformance scoreboard and comparison screenshots are committed, and the README accurately documents the finished emulator. The phase ends at milestone gate 7.

## Final Validation Checklist

- [ ] Blood 0.0.23 is pinned in `package.blood`, and `./dev check`, `./dev test`, `./dev lint`, and `./dev format` are clean.
- [ ] The Genesis Plus GX oracle (commit `5d0164bc3f6795c84bc1f0035554743d14604acc`) builds from the verified source archive and passes 100% self-comparison on framebuffers and audio.
- [ ] Every manifest entry is fetched or built and matches its recorded SHA-256, and neither Genesis Plus GX source nor unredistributed ROM binaries are committed.
- [ ] All 125 verified `SingleStepTests/m68000` instruction files pass 100% (`TAS` and `TRAPV` reported separately as documented upstream exceptions, with Genesis `TAS` hardware behavior verified by unit tests).
- [ ] All 1,604 `SingleStepTests/z80` instruction files, `ZEXDOC`, and `ZEXALL` pass 100%, and 68k/Z80 `BUSREQ`/`RESET`/bank arbitration passes all unit tests.
- [ ] All seven `md_test/` hardware test ROMs (`vdpfifotesting`, `spritemaskingtestrom`, `dma_speed_test_v2`, `misc_test_v2`, `test_cpu_speed_v10`, `test_inst_speed`, `softchecker`) and the `av-test-roms` Mega Drive suite (`testcard`, `inputtest`, `overscan`) match the Genesis Plus GX oracle framebuffers.
- [ ] 3x-upscaled side-by-side comparison PNGs (`genesis.blood` vs oracle with pixel-diff counts) are generated by `./dev screenshots` and committed for every visual phase.
- [ ] YM2612 FM/DAC and SN76489 PSG stereo PCM audio captures match the oracle within manifest tolerance and never silently drop audio.
- [ ] Flat ROMs, Sega `0xA130F1` SRAM mapping, SSF2 banking, odd/even/16-bit SRAM, I2C EEPROM, and single-ROM `.zip` archives load cleanly; unsupported formats fail loudly.
- [ ] Battery `.sav` writes are atomic, `.bgen` save states are versioned and round-trip deterministically, and rewind is bounded.
- [ ] The SDL3 3.4.22 front end supports resizing, fullscreen, integer and aspect scaling, drag-and-drop, the Open dialog, 3-button/6-button keyboard and gamepad input via `controls.json`, and a bounded audio queue.
- [ ] The MCP server exposes load, reset, step, input, memory, screenshot, audio capture, and save-state tools, and repeated headless runs are byte-deterministic with stable resident memory.
- [ ] The code contains no stubs, placeholders, or skipped tests, and unimplemented behavior fails loudly.
- [ ] Each phase scoreboard `conformance/reports/phase-N.md` is committed, and the README documents how to build, run, and validate `genesis`.
