#!/usr/bin/env bash
# Invalid CLI and MCP input must fail cleanly (usage errors exit 2) and
# rejected MCP calls must leave the machine usable and unchanged.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GEN="$ROOT/build/genesis"
fail=0
WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

python3 - "$WORKDIR/loop.md" <<'PY'
import pathlib, struct, sys
data = bytearray(0x400)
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
p32(416, 0); p32(420, 0x3FF); p32(424, 0x00FF0000); p32(428, 0x00FFFFFF)
data[432:444] = b"RA          "
put(496, b"JUE".ljust(16, b'\0'))
put(0x200, b'\x60\xfe')
pathlib.Path(sys.argv[1]).write_bytes(bytes(data))
PY
ROM="$WORKDIR/loop.md"
cp "$ROM" "$WORKDIR/loop.txt"

expect_exit() {
  local want="$1"
  local label="$2"
  shift 2
  set +e
  "$@" >"$WORKDIR/invalid.out" 2>"$WORKDIR/invalid.err"
  local got=$?
  set -e
  if [[ "$got" -eq "$want" ]]; then
    echo "PASS $label"
  else
    echo "FAIL $label exit $got want $want"
    fail=1
  fi
}

expect_exit 2 "frames not a number" "$GEN" --headless --frames abc "$ROM"
expect_exit 2 "frames overflow" "$GEN" --headless --frames 4294967297 "$ROM"
expect_exit 2 "frames zero" "$GEN" --headless --frames 0 "$ROM"
expect_exit 2 "duplicate frames" "$GEN" --headless --frames 1 --frames 2 "$ROM"
expect_exit 2 "region bogus equals" "$GEN" --headless --region=bogus "$ROM"
expect_exit 2 "region bogus spaced" "$GEN" --headless --region bogus "$ROM"
expect_exit 2 "unknown option" "$GEN" --headless --bogus "$ROM"
expect_exit 2 "flag as value" "$GEN" --headless --rgb --wav "$ROM"
expect_exit 2 "missing value" "$GEN" --headless --rgb
expect_exit 1 "missing rom file" "$GEN" --headless "$WORKDIR/nope.md"
expect_exit 1 "bad extension" "$GEN" --headless "$WORKDIR/loop.txt"
expect_exit 2 "duplicate headless" "$GEN" --headless --headless --frames 1 "$ROM"
expect_exit 2 "duplicate rgb" "$GEN" --headless --rgb "$WORKDIR/a.rgb" --rgb "$WORKDIR/b.rgb" "$ROM"
expect_exit 2 "duplicate region cross-form" "$GEN" --headless --region pal --region=pal "$ROM"
expect_exit 2 "checkpoint not a number" "$GEN" --headless --checkpoint abc "$ROM"
expect_exit 2 "pad invalid" "$GEN" --headless --pad 4 "$ROM"
expect_exit 2 "press malformed" "$GEN" --headless --press xyz "$ROM"
expect_exit 2 "multiple roms" "$GEN" --headless "$ROM" "$ROM"
expect_exit 1 "input file missing" "$GEN" --headless --input "$WORKDIR/nope.txt" "$ROM"
expect_exit 1 "info file missing" "$GEN" --info "$WORKDIR/nope.md"

python3 - "$GEN" "$ROM" <<'PY'
import json, re, subprocess, sys
gen, rom = sys.argv[1], sys.argv[2]

def session(calls):
    lines = [json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"genesis_load","arguments":{"path":rom}}})]
    for i, call in enumerate(calls, start=2):
        lines.append(json.dumps({"jsonrpc":"2.0","id":i,"method":"tools/call","params":call}))
    lines.append(json.dumps({"jsonrpc":"2.0","id":99,"method":"tools/call","params":{"name":"genesis_status","arguments":{}}}))
    proc = subprocess.run([gen, "--mcp"], input="\n".join(lines) + "\n", text=True, capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"mcp exited {proc.returncode}: {proc.stderr}")
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

def frame_of(reply):
    text = reply["result"]["content"][0]["text"]
    m = re.search(r"frame=(\d+)", text)
    return int(m.group(1)) if m else None

def check(label, call):
    replies = session([call])
    bad = replies[1]["result"]
    if not bad.get("isError"):
        raise SystemExit(f"FAIL {label}: call was accepted: {bad}")
    if frame_of(replies[2]) != 0:
        raise SystemExit(f"FAIL {label}: rejected call advanced the machine: {replies[2]}")
    print(f"PASS {label}")

check("step frames string", {"name":"genesis_step","arguments":{"frames":"abc"}})
check("step frames negative", {"name":"genesis_step","arguments":{"frames":-5}})
check("step frames over cap", {"name":"genesis_step","arguments":{"frames":999999}})
check("step instructions fractional", {"name":"genesis_step","arguments":{"instructions":1.5}})
check("input port wrap", {"name":"genesis_input","arguments":{"port":257,"buttons":1}})
check("input buttons overflow", {"name":"genesis_input","arguments":{"port":0,"buttons":70000}})
check("read_memory past end", {"name":"genesis_read_memory","arguments":{"address":16777215,"length":2}})
check("read_memory too long", {"name":"genesis_read_memory","arguments":{"address":0,"length":5000}})
check("write_memory empty hex", {"name":"genesis_write_memory","arguments":{"address":0,"hex":""}})
check("write_memory odd hex", {"name":"genesis_write_memory","arguments":{"address":0,"hex":"abc"}})
check("unknown tool", {"name":"genesis_bogus","arguments":{}})

# Transactional: a rejected step must not advance the frame counter.
replies = session([
    {"name":"genesis_step","arguments":{"frames":3}},
    {"name":"genesis_step","arguments":{"frames":"bad"}},
    {"name":"genesis_step","arguments":{"frames":2}},
])
frames = [frame_of(r) for r in replies[1:]]
if frames[0] != 3 or not replies[2]["result"].get("isError") or frames[2] != 5:
    raise SystemExit(f"FAIL transactional step: {frames} {[r['result'] for r in replies[1:]]}")
print("PASS transactional step")
PY

# Unterminated final message at EOF must still be answered.
python3 - "$GEN" "$WORKDIR/eof.out" <<'PY'
import subprocess, sys
gen, out_path = sys.argv[1], sys.argv[2]
proc = subprocess.run([gen, "--mcp"], input=b'{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}', capture_output=True, timeout=10)
with open(out_path, "wb") as fh:
    fh.write(proc.stdout)
sys.exit(proc.returncode)
PY
if [[ $? -ne 0 ]]; then fail=1; fi
if grep -q '"tools"' "$WORKDIR/eof.out"; then
  echo "PASS mcp eof flush"
else
  echo "FAIL mcp eof flush"
  fail=1
fi


# Framed (Content-Length) transport: replies must match the NDJSON oracle,
# split writes must reassemble, and oversized lengths must error, not trap.
python3 - "$GEN" "$ROM" <<'PY'
import json, subprocess, sys, time
gen, rom = sys.argv[1], sys.argv[2]
calls = [
    {"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"genesis_load","arguments":{"path":rom}}},
    {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"genesis_step","arguments":{"frames":3}}},
    {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"genesis_status","arguments":{}}},
]
def frame(msg):
    body = json.dumps(msg).encode()
    return b"Content-Length: %d\r\n\r\n" % len(body) + body
def deframe(data):
    out = []
    while data:
        head, rest = data.split(b"\r\n\r\n", 1)
        n = int(head.split(b":")[1].strip())
        out.append(json.loads(rest[:n]))
        data = rest[n:]
    return out
stream = b"".join(frame(c) for c in calls)
proc = subprocess.run([gen, "--mcp"], input=stream, capture_output=True, timeout=15)
framed_replies = deframe(proc.stdout)
nd = subprocess.run([gen, "--mcp"], input=("\n".join(json.dumps(c) for c in calls) + "\n").encode(), capture_output=True, timeout=15)
nd_replies = [json.loads(line) for line in nd.stdout.decode().splitlines() if line.strip()]
if framed_replies != nd_replies:
    raise SystemExit(f"FAIL framed replies diverge: {framed_replies} vs {nd_replies}")
print("PASS framed matches ndjson oracle")
# Split writes across chunk boundaries.
proc = subprocess.Popen([gen, "--mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
proc.stdin.write(stream[:17]); proc.stdin.flush(); time.sleep(0.05)
proc.stdin.write(stream[17:80]); proc.stdin.flush(); time.sleep(0.05)
proc.stdin.write(stream[80:]); proc.stdin.close()
split_replies = deframe(proc.stdout.read())
proc.wait(timeout=10)
if split_replies != nd_replies:
    raise SystemExit(f"FAIL split framed replies diverge: {split_replies}")
print("PASS framed split writes")
# Oversized declared length: JSON-RPC error, no trap (exit != 101, no "trap" on stderr).
proc = subprocess.run([gen, "--mcp"], input=b"Content-Length: 99999999999999999999999\r\n\r\n{}", capture_output=True, timeout=10)
if proc.returncode == 101 or b"trap" in proc.stderr:
    raise SystemExit(f"FAIL oversized framed input trapped: rc={proc.returncode} err={proc.stderr!r}")
if b"-32700" not in proc.stdout:
    raise SystemExit(f"FAIL oversized framed input not answered: {proc.stdout!r} rc={proc.returncode}")
print("PASS framed oversized rejected without trap")
PY
exit "$fail"
