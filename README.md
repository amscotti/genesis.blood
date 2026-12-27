# genesis.blood

*A Sega Genesis / Mega Drive emulator written in Blood*

genesis.blood is a Sega Genesis / Mega Drive emulator written in Blood 0.0.23. It ships as `genesis`, with an SDL3 3.4.22 desktop front end and a headless MCP server for observation and control.

## Spec-first conformance

The emulator is built against CPU instruction suites, hardware test ROMs, and a reference oracle from the start. Before any emulator code is written, the project sets up its validation system:

- **Reference oracle.** `libretro/Genesis-Plus-GX` (commit `5d0164bc3f6795c84bc1f0035554743d14604acc`), driven headlessly through a small C libretro host, is the authority for canonical RGB888 framebuffer and 44,100 Hz stereo PCM audio checkpoints.
- **CPU suites.** `SingleStepTests/m68000` for the Motorola 68000, and `SingleStepTests/z80` plus `ZEXDOC` and `ZEXALL` for the Zilog Z80 sound coprocessor.
- **Hardware test ROMs.** VDP FIFO, sprite masking, DMA speed, CPU/instruction timing, and system sanity ROMs (`vdpfifotesting`, `spritemaskingtestrom`, `dma_speed_test_v2`, `misc_test_v2`, `test_cpu_speed_v10`, `test_inst_speed`, `softchecker`) plus the MIT-licensed `av-test-roms` Mega Drive suite (`testcard`, `inputtest`, `overscan`).
- **Tiered scoreboard & visual diffs.** Each phase adds the tests for the hardware it implements, and visual phases emit 3x-upscaled side-by-side comparison PNGs (`genesis.blood` vs oracle) with exact pixel-diff counts.

Development is milestone-gated. Each phase ends with a committed scoreboard, so progress can be reviewed and work can pause or continue cleanly between phases.

## Development plan

The full plan, including architecture, pinned oracle and suite checksums, phases, validation criteria, and definitions of done, is in [DEV_PLAN.md](DEV_PLAN.md).

## Workflow

Blood 0.0.23 is pinned in `package.blood`. `./tools/install-blood.sh` installs that release after checking `SHA256SUMS.txt`. SDL 3.4.22 is fetched, SHA-256-verified, and installed into `third_party/sdl3` by `./tools/install-sdl3.sh` when `./dev` needs it. The `./dev` driver runs the same commands locally and in CI:

- `./dev check`, `./dev test`, `./dev lint`, `./dev format`
- `./dev build` produces `build/genesis`
- `./dev oracle` builds the pinned Genesis Plus GX oracle and fetches every manifest suite. `av-test-roms` is built with the SHA-256-pinned `m68k-elf` toolchain named in `conformance/manifest.toml`. The three ROM binaries are verified against that manifest and are never committed.
- `./dev conform` writes the phase scoreboard
- `./dev screenshots` writes 3x-upscaled side-by-side comparison PNGs, including MCP screenshot and SDL3 present captures

## Running genesis

`genesis --version` prints the version. `genesis --m68000-suite FILE` runs one pinned `SingleStepTests/m68000` `json.bin` file and prints `passed N failed N total N`. `genesis --z80-suite FILE` runs one pinned `SingleStepTests/z80` JSON file and prints the same score line. `genesis --zex FILE` runs `zexdoc.com` or `zexall.com` on the standalone Z80 CP/M harness.

`./dev build` writes `build/genesis`. On Linux the binary records an rpath to `third_party/sdl3/lib` and `./dev build` also copies `libSDL3.so*` into `build/`, so `./build/genesis --version`, `./build/genesis --mcp`, and `./build/genesis --headless` start with `LD_LIBRARY_PATH` unset.

`./build/genesis <rom>` opens the SDL3 desktop window. The window is resizable, F11 toggles fullscreen, F2 cycles integer and aspect-preserving scaling, and F3 switches 4:3 display-aspect correction versus square pixels. Keyboard and SDL3 gamepads map to 3-button and 6-button joypads through `controls.json`. Drop a `.md`, `.bin`, `.gen`, or `.zip` ROM onto the window, or press O to open the file dialog. Stereo 44,100 Hz audio plays through a bounded SDL3 queue. `--region auto|ntsc-u|ntsc-j|pal` selects the console region. `--sdl-verify N --present PATH --window PATH` presents N frames, reads back the presented RGB888 framebuffer from the SDL renderer, and writes the window capture.

`./build/genesis --headless --region auto|ntsc-u|ntsc-j|pal --frames N --checkpoint N --rgb PATH --wav PATH` loads a `.md`, `.bin`, `.gen`, or single-ROM `.zip` cartridge, runs the YM7101, YM2612, SN76489, and joypads through the checkpoint frame, and writes an RGB888 framebuffer plus a 44,100 Hz stereo 16-bit WAV capture. `--press FRAME:MASK` and `--press2 FRAME:MASK` hold libretro joypad bits from that frame, matching the oracle. `--pad 3|6` forces a 3-button or 6-button pad. `--save-state PATH` writes a versioned `.bgen` snapshot, `--load-state PATH` restores one, and `--rewind N` restores an earlier frame from a bounded ring.

`./build/genesis --mcp` serves Model Context Protocol JSON-RPC on standard input and output, using either newline-delimited messages or `Content-Length` framing. The tools are `genesis_load`, `genesis_reset`, `genesis_step`, `genesis_input`, `genesis_read_memory`, `genesis_write_memory`, `genesis_screenshot`, `genesis_audio_capture`, and `genesis_state`.

Interleaved `.smd` images, empty or multi-ROM archives, unsupported hardware, and unknown `.bgen` versions fail loudly.
