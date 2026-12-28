# Changelog

## Unreleased

- Toolchain upgraded Blood 0.0.23 → 0.0.25 (via the `0.0.24` migration:
  `blood pkg update` + `blood rewrite --to 0.0.24 --from 0.0.23 --apply`;
  no source renames applied to this codebase). Pins updated in
  `package.blood`, `tools/install-blood.sh` (new SHA-256 pins), and `dev`.
  0.0.25 also brings the cold-check/query performance fixes and the
  `view_escapes` loop-temporary fix, plus `test_caps` handling for
  `test_deps` derives.

Hardening pass informed by the sibling `nes.blood` project (and two things
we learned the hard way):

- macOS build/test/run fixed (SDL dylib discovery, rpath collision, library
  copy); oracle now builds on macOS with `platform=osx`.
- YM2612 no longer traps on feedback > 0; PSG output is transition-integrated
  instead of aliased; high-pass filter clamps instead of overflowing.
- VDP: Plane A/B fine-scroll partial columns, VS-mode shared partial scroll,
  interlace mode 2 line doubling, STE two-stage sprite merging, reg16
  size-2 tables, mode-4 `vc_max`, CRAM/reg7 current-line remap.
- Battery saves are persisted in every production path (headless, desktop,
  MCP) and relinked atomically; size-mismatched `.sav` files now fail loudly.
- Savestates are format v2 (ROM CRC32 identity + whole-blob CRC32) with
  semantic range validation; ROM CRC is cached at load instead of recomputed
  per save/rewind frame.
- MCP: `genesis_status`, `genesis_debug_state`, and `genesis_rewind` tools;
  step/read/write bounds are validated before mutating; oversized or
  unterminated framed messages produce JSON-RPC errors instead of traps or
  silent drops; EOF flushes a final unterminated message.
- CLI: duplicate options and flag-as-value are usage errors (exit 2),
  `--region=` is parsed and validated, integers no longer wrap mod 2^32,
  `--info` prints a cartridge summary, `--input` plays span scripts, and
  headless stats gain `frame_crc32`/`wram_crc32`/`elapsed_ns`.
- Live rewind ring (circular, byte-bounded) wired into desktop (F9) and MCP;
  reset is now an in-memory power cycle that preserves battery RAM.
- Settings persistence (scale/aspect/fullscreen/last ROM) under
  `$XDG_CONFIG_HOME/genesis.blood/`; resuming with no ROM argument reopens
  the last game.
- Tests: seeded fuzz mutations for ROM/ZIP/savestate parsers, ROM-free
  `tests/ship.sh` + `tests/invalid_input.sh` integration suites wired into
  `./dev test`, and a `./dev bench` determinism/speed harness.
- Release packaging (`./dev package <name>`): bundled SDL3, extracted-archive
  smoke run, deterministic tarball, `SHA256SUMS.txt`.
- CI now builds the binary and fails on unformatted-tree diffs; the
  conformance screenshot tool exits nonzero on any pixel difference, and
  TAS/TRAPV regressions fail the gate.
