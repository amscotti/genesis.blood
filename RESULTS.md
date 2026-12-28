# Verification results

Last verified locally on 2026-12-27 (macOS arm64, Blood 0.0.25) and in CI
(Ubuntu, Linux x86-64). The authoritative per-phase evidence remains
`conformance/reports/phase-*.md` with side-by-side PNGs; this file is the
curated summary.

| Check | Result |
|---|---|
| `blood check` | ok |
| `blood lint` | clean (4 pre-existing `large_copy_struct` advisories on the audio chip structs) |
| `./dev test` | 152 Blood test cases (incl. seeded fuzz mutations of ROM/ZIP/savestate parsers, `pkg/verify` property tests for ZIP/PNG/settings/SRAM-lanes/PSG averaging/MCP sequences/input scripts/settings paths/CRC32/header fields/BadSavSize/power-cycle/live-rewind, and exhaustive model conformance for the rewind ring) + `tests/invalid_input.sh` + `tests/ship.sh` integration suites |
| SingleStepTests/m68000 | 125/125 verified files (2500/2500 each); `TAS`/`TRAPV` executed and reported separately as upstream exceptions, also clean |
| SingleStepTests/z80 + ZEXDOC/ZEXALL | 1604/1604 files, 1,604,000 cases; ZEXDOC/ZEXALL all groups OK |
| Hardware test ROMs vs Genesis Plus GX oracle | 7/7 md_test ROMs pixel-exact at their checkpoints (0 differing pixels) |
| av-test-roms (testcard/inputtest/overscan) | pixel-exact on Linux; on macOS they need `m68k-elf-gcc` (pinned toolchain archives are Linux-only) |
| Audio vs oracle | 3/3 synthetic cases within tolerance (corr ≥ 0.985, RMS ≤ 544 vs limits 0.95/1200), byte-identical across reruns |
| `./dev bench` | synthetic-ROM headless fps + frame/WRAM CRC determinism (see `./dev bench` output) |
| Release packaging | `./dev package <name>` bundles the pinned SDL3 next to the binary, smoke-runs the packaged binary, and writes a deterministic tarball + `SHA256SUMS.txt` |

Known gaps (documented, not hidden): Mode 4 (SMS) VRAM rearrangement is not
implemented; the Phase 7 conformance gate is currently generated with
`PHASE = 7` hardcoded in the runner, so earlier phase reports are historical
artifacts; `DEV_PLAN.md` checkboxes predate the shipped phases and are kept
as the original spec rather than a live checklist.
