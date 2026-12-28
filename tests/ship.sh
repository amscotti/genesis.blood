#!/usr/bin/env bash
# Battery saves, save states, CLI surface, MCP behaviour, determinism.
# All ROMs are generated here so the suite stays ROM-free.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GEN="$ROOT/build/genesis"
fail=0
pass() { echo "PASS $1"; }
bad() { echo "FAIL $1"; fail=1; }

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

python3 - "$WORKDIR" <<'PY'
import pathlib, struct, sys
root = pathlib.Path(sys.argv[1])

def rom(size, code, sram=False):
    data = bytearray(size)
    def put(at, blob): data[at:at+len(blob)] = blob
    def p32(at, v): put(at, struct.pack('>I', v))
    def p16(at, v): put(at, struct.pack('>H', v))
    p32(0, 0x00FFFE00); p32(4, 0x200)
    put(0x100, b"SEGA MEGA DRIVE ")
    put(0x110, b"(C)BLOOD 2026   ")
    put(0x120, b"GENESIS BLOOD SYNTH".ljust(48, b' '))
    put(0x150, b"GENESIS BLOOD SYNTH".ljust(48, b' '))
    put(0x180, b"GM 00000000-00  ")
    p16(398, 0x1234)
    put(400, b"J".ljust(16, b'\0'))
    p32(416, 0); p32(420, size - 1); p32(424, 0x00FF0000); p32(428, 0x00FFFFFF)
    if sram:
        data[432:436] = b'RA' + bytes([0xF8, 0x20])
        p32(436, 0x200001); p32(440, 0x2000FF)
    put(496, b"JUE".ljust(16, b'\0'))
    put(0x200, code)
    return bytes(data)

battery_code = bytes.fromhex('41F900200001103C0042108060FE')
loop_code = bytes.fromhex('60FE')
(root / "battery.md").write_bytes(rom(0x200000, battery_code, sram=True))
(root / "loop.md").write_bytes(rom(0x400, loop_code))
PY

"$GEN" --headless --frames 2 --checkpoint 2 "$WORKDIR/battery.md" >/dev/null
if [[ -f "$WORKDIR/battery.sav" ]] && python3 -c 'import pathlib,sys; d=pathlib.Path(sys.argv[1]).read_bytes(); sys.exit(0 if len(d)==128 and d[0]==0x42 else 1)' "$WORKDIR/battery.sav"; then
  pass battery-write
else
  bad battery-write
fi
if [[ -e "$WORKDIR/battery.sav.tmp" ]]; then
  bad sav-tmp-left
else
  pass sav-atomic
fi

python3 - "$WORKDIR/battery.sav" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
data = bytearray(p.read_bytes())
data[0] = 0xA5
p.write_bytes(data)
PY
python3 - "$GEN" "$WORKDIR/battery.md" <<'PY'
import json, subprocess, sys
gen, rom = sys.argv[1], sys.argv[2]
lines = [
    json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"genesis_load","arguments":{"path":rom}}}),
    json.dumps({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"genesis_read_memory","arguments":{"address":2097153,"length":1}}}),
]
proc = subprocess.run([gen, "--mcp"], input="\n".join(lines) + "\n", text=True, capture_output=True)
if proc.returncode != 0:
    raise SystemExit(proc.stderr)
reply = json.loads(proc.stdout.splitlines()[1])
text = reply["result"]["content"][0]["text"]
if text != "a5":
    raise SystemExit(f"reloaded battery byte {text!r}")
PY
pass battery-reload

printf 'xx' > "$WORKDIR/battery.sav"
if "$GEN" --headless --frames 1 --checkpoint 1 "$WORKDIR/battery.md" >/dev/null 2>"$WORKDIR/sav.err"; then
  bad truncated-sav
else
  if grep -q "battery save" "$WORKDIR/sav.err"; then
    pass truncated-sav
  else
    bad truncated-sav
    cat "$WORKDIR/sav.err"
  fi
fi

"$GEN" --headless --frames 2 --checkpoint 2 "$WORKDIR/loop.md" >/dev/null
if [[ -e "$WORKDIR/loop.sav" ]]; then
  bad plain-no-sav
else
  pass plain-no-sav
fi

"$GEN" --headless --frames 8 --checkpoint 8 --rgb "$WORKDIR/full.rgb" --wav "$WORKDIR/full.wav" --save-state "$WORKDIR/full.bgen" "$WORKDIR/loop.md" >/dev/null
"$GEN" --headless --frames 4 --checkpoint 4 --wav "$WORKDIR/mid.wav" --save-state "$WORKDIR/mid.bgen" "$WORKDIR/loop.md" >/dev/null
"$GEN" --headless --frames 8 --checkpoint 8 --rgb "$WORKDIR/resumed.rgb" --wav "$WORKDIR/resumed.wav" --load-state "$WORKDIR/mid.bgen" --save-state "$WORKDIR/resumed.bgen" "$WORKDIR/loop.md" >/dev/null
if cmp -s "$WORKDIR/full.rgb" "$WORKDIR/resumed.rgb" && cmp -s "$WORKDIR/full.wav" "$WORKDIR/resumed.wav"; then
  pass state-file-roundtrip
else
  bad state-file-roundtrip
fi

printf 'BGEN' > "$WORKDIR/bad.bgen"
if "$GEN" --headless --frames 1 --checkpoint 1 --load-state "$WORKDIR/bad.bgen" "$WORKDIR/loop.md" >/dev/null 2>"$WORKDIR/state.err"; then
  bad truncated-state
else
  if grep -q "save state" "$WORKDIR/state.err"; then
    pass truncated-state
  else
    bad truncated-state
    cat "$WORKDIR/state.err"
  fi
fi

"$GEN" --help | grep -q "usage: genesis"
"$GEN" --version >/dev/null
version="$(awk '/version:/ { gsub(/"/, "", $2); print $2; exit }' "$ROOT/package.blood")"
version_out="$("$GEN" --version)"
test "$version_out" = "genesis $version"
pass cli-help-version

"$GEN" "$WORKDIR/loop.md" --headless --frames 2 --checkpoint 2 >/dev/null
pass cli-flag-order

"$GEN" --headless --frames 6 --checkpoint 6 --rgb "$WORKDIR/det1.rgb" --wav "$WORKDIR/det1.wav" "$WORKDIR/loop.md" >/dev/null
"$GEN" --headless --frames 6 --checkpoint 6 --rgb "$WORKDIR/det2.rgb" --wav "$WORKDIR/det2.wav" "$WORKDIR/loop.md" >/dev/null
if cmp -s "$WORKDIR/det1.rgb" "$WORKDIR/det2.rgb" && cmp -s "$WORKDIR/det1.wav" "$WORKDIR/det2.wav"; then
  pass determinism
else
  bad determinism
fi

python3 - "$GEN" "$WORKDIR/loop.md" "$WORKDIR" <<'PY'
import json, subprocess, sys
gen, rom, work = sys.argv[1], sys.argv[2], sys.argv[3]

def run(lines):
    proc = subprocess.run([gen, "--mcp"], input=lines, text=True, capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"mcp exit {proc.returncode}: {proc.stderr}")
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

rows = run("[]\n{\n")
codes = [r.get("error", {}).get("code") for r in rows]
if -32700 not in codes:
    raise SystemExit(f"malformed JSON not answered with -32700: {rows}")

quoted = work + '/quote"rom.md'
open(quoted, "wb").write(open(rom, "rb").read())
calls = [
    {"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"genesis_load","arguments":{"path": quoted}}},
    {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"genesis_step","arguments":{"frames":10}}},
    {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"genesis_rewind","arguments":{"frames":4}}},
    {"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"genesis_debug_state","arguments":{}}},
    {"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"genesis_status","arguments":{}}},
]
rows = run("\n".join(json.dumps(c) for c in calls) + "\n")
def text(row): return row["result"]["content"][0]["text"]
if 'quote"rom.md' not in text(rows[0]):
    raise SystemExit(rows[0])
if text(rows[1]) != "frame=10":
    raise SystemExit(rows[1])
if text(rows[2]) != "frame=6":
    raise SystemExit(f"rewind landed on {rows[2]}")
if "pc=" not in text(rows[3]):
    raise SystemExit(rows[3])
if "loaded=true" not in text(rows[4]) or "frame=6" not in text(rows[4]):
    raise SystemExit(rows[4])
print("mcp checks ok")
PY
pass mcp-ship

python3 - "$GEN" "$WORKDIR" <<'PY'
import json, subprocess, sys, pathlib
gen, work = sys.argv[1], sys.argv[2]
rom = str(pathlib.Path(work) / "battery.md")
sav = pathlib.Path(work) / "battery.sav"
sav.write_bytes(bytes(128))
lines = [
    json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"genesis_load","arguments":{"path":rom}}}),
    json.dumps({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"genesis_step","arguments":{"frames":2}}}),
]
proc = subprocess.run([gen, "--mcp"], input="\n".join(lines) + "\n", text=True, capture_output=True)
if proc.returncode != 0:
    raise SystemExit(proc.stderr)
if not sav.exists() or sav.read_bytes()[0] != 0x42:
    raise SystemExit("mcp step did not flush battery save")
print("mcp battery flush ok")
PY
pass mcp-battery-flush

exit "$fail"
