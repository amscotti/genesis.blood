# genesis.blood architecture

How the code is organized, where the Blood-version coupling lives, and how
to upgrade the toolchain without archaeology. Current pin: see
`package.blood` (`toolchain:`) — that file is the single source of truth;
`dev` and `tools/install-blood.sh` derive the expected version from it.

## Layers

Everything lives in one package (`namespace genesis`) but splits by
responsibility. Priv visibility is per-namespace, so treat these file groups
as the module boundaries:

| Layer | Files | Host access |
|---|---|---|
| Pure emulation core | `m68k*.blood`, `z80*.blood`, `genesis.blood` (Z80 bus), `system.blood` (scheduler/bus), `vdp*.blood`, `ym2612*.blood`, `psg.blood`, `audio.blood`, `cartridge.blood`, `header.blood`, `eeprom.blood`, `zip.blood`, `savestate.blood`, `png.blood`, `scale.blood`, `input_script.blood` | none — no `std.sys.*` calls; deterministic given ROM + inputs |
| Live machine (in-process sessions) | `machine.blood`, `romload.blood`, `save.blood` | `std.sys.Fs` only, for ROM/save loading and battery persistence |
| JSON helpers | `json_helpers.blood` | none (pure `std.json.Cursor` wrappers) |
| Hosts (roots) | `main.blood`, `desktop.blood`, `mcp.blood`, `host.blood`, `controls.blood`, `settings.blood`, `*_suite.blood`/`z80_zex.blood` (file I/O for suite runners) | `std.sys.Host` bundle, `HostSdl`/`HostIo` FFI services declared in `host.blood` |

Rules of thumb:

- New emulation code goes in the core layer and must not gain host needs.
  If it needs files/clock/stdout, it belongs in a host or in `machine.blood`.
- FFI surface is exactly `host.blood` (`blood_sdl_*`, `blood_host_*`
  patterns in `package.blood`'s `ffi.symbols`). SDL/os specifics never leak
  past `desktop.blood`/`host.blood`.
- Serialization formats are versioned and self-describing: `.bgen`
  savestates (v2: magic, version, ROM length+CRC32, whole-blob CRC32),
  `.sav` battery files (size must match the cartridge), settings JSON.
  Format changes bump the version and keep a strict decoder; never add
  trailing-field sniffing.

## Blood version coupling (upgrade surface)

Pin lives in `package.blood` (`toolchain:`). Everything else derives:

- `dev` — `blood_version_ok` and the install prefix derive from the pin.
- `tools/install-blood.sh` — derives `VERSION` from the pin; the per-platform
  SHA-256 digests are keyed to `PINNED_KNOWN` and fail loudly on mismatch.
  This is the one place hashes must be edited per release.
- CI step names are version-free on purpose.

Stdlib/compiler APIs this codebase leans on hardest (check these first after
an upgrade): `std.json.Cursor` (all via `json_helpers.blood`),
`std.compress.deflate` (ZIP + PNG), `std.hash.crc32`, `std.sys.Fs/Stdio/Env`
(service signatures), `std.r#test.TempDir`, `pkg/verify` (test-only dep).

### Upgrade runbook

1. Read the new release notes + `share/migrations/UPGRADE.md` in the new
   toolchain (`blood guide upgrading`).
2. Update the three `pinned=` digests in `tools/install-blood.sh` and
   `PINNED_KNOWN` from the release `SHA256SUMS.txt`; run the installer.
3. `BLOOD_TOOLCHAIN=local blood pkg update` (refreshes `package.lock`,
   e.g. the `verify` test dep).
4. `BLOOD_TOOLCHAIN=local blood rewrite --to <new> --from <old>` (dry run),
   review, then `--apply --allow-dirty`.
5. Bump `toolchain:` in `package.blood` to the new version.
6. Gates: `./dev format`, `./dev check`, `./dev lint`, `./dev test`,
   `./dev build`, `./dev package <name>` smoke, and the conformance
   spot-check (ROMs/audio/suites vs the pinned oracle in
   `conformance/oracle/`).
7. Update the version references in `README.md`/`RESULTS.md` and add a
   `CHANGELOG.md` entry.

## Testing strategy

Four layers, strongest first for hardware fidelity:

1. **Reference suites** — SingleStepTests (68000/Z80 instruction truth) and
   hardware ROMs vs the pinned Genesis Plus GX oracle (`./dev conform`).
   These are the authority for CPU/VDP/audio behavior; unit tests never
   override them.
2. **Model checking** (`pkg/verify.Model` explore+conform) — for pure state
   machines with a crisp oracle model. Currently: the rewind ring
   (`src/property_tests.blood`). Add a model when a component has subtle
   index/state arithmetic and a simple list/queue semantics.
3. **Property tests** (`verify.property`, Tape draws) — round-trips and
   invariants: ZIP/PNG/settings serialization, SRAM lane model, PSG average
   conservation, MCP action sequences vs a frame-counter model.
4. **Seeded fuzz + unit tests** — mutation fuzzing of hostile parsers
   (ROM/ZIP/savestate bytes must fail with typed errors, never trap) and
   deterministic unit tests for everything else, plus ROM-free subprocess
   integration (`tests/ship.sh`, `tests/invalid_input.sh`) for CLI/MCP/
   battery/savestate behavior end to end.

Rule: a new feature ships with the cheapest layer that can actually catch
its failure mode — subprocess tests for CLI/MCP/battery paths, properties
for codecs and parsers, a model for state machines, suites/oracle for
hardware behavior.
