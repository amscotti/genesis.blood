"""Drive genesis --mcp over NDJSON JSON-RPC and capture screenshots."""

from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

from pngutil import read_png_rgb

ROOT = Path(__file__).resolve().parents[2]
GENESIS = ROOT / "build" / "genesis"


def libretro_to_md(mask: int) -> int:
    bits = 0
    if mask & (1 << 4):
        bits |= 0x0001
    if mask & (1 << 5):
        bits |= 0x0002
    if mask & (1 << 6):
        bits |= 0x0004
    if mask & (1 << 7):
        bits |= 0x0008
    if mask & (1 << 0):
        bits |= 0x0010
    if mask & (1 << 8):
        bits |= 0x0020
    if mask & (1 << 1):
        bits |= 0x0040
    if mask & (1 << 3):
        bits |= 0x0080
    if mask & (1 << 11):
        bits |= 0x0100
    if mask & (1 << 9):
        bits |= 0x0200
    if mask & (1 << 10):
        bits |= 0x0400
    if mask & (1 << 2):
        bits |= 0x0800
    return bits


def parse_press(text: str | None) -> tuple[int, int] | None:
    if not text:
        return None
    frame_s, mask_s = str(text).split(":", 1)
    return int(frame_s), int(mask_s)


class McpClient:
    def __init__(self) -> None:
        self.proc = subprocess.Popen(
            [str(GENESIS), "--mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self._id = 0

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=30)

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        payload = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            payload["params"] = params
        assert self.proc.stdin is not None
        assert self.proc.stdout is not None
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"MCP server closed stdout: {err}")
        return json.loads(line)

    def call(self, name: str, arguments: dict | None = None) -> dict:
        reply = self.request("tools/call", {"name": name, "arguments": arguments or {}})
        if "error" in reply:
            raise RuntimeError(f"MCP {name} failed: {reply['error']}")
        result = reply["result"]
        if result.get("isError"):
            raise RuntimeError(f"MCP {name} tool error: {result}")
        return result


def mcp_capture_rgb(case: dict) -> tuple[int, int, bytes, Path]:
    client = McpClient()
    try:
        client.request("initialize", {})
        listed = client.request("tools/list")
        names = {tool["name"] for tool in listed["result"]["tools"]}
        required = {
            "genesis_load",
            "genesis_reset",
            "genesis_step",
            "genesis_input",
            "genesis_read_memory",
            "genesis_write_memory",
            "genesis_screenshot",
            "genesis_audio_capture",
            "genesis_state",
            "genesis_status",
            "genesis_debug_state",
            "genesis_rewind",
        }
        missing = required - names
        if missing:
            raise RuntimeError(f"MCP tools/list missing {sorted(missing)}")
        load_args = {"path": str(case["path"]), "region": case["region"]}
        if case.get("pad"):
            load_args["pad"] = str(case["pad"])
        client.call("genesis_load", load_args)
        press0 = parse_press(case.get("press"))
        press1 = parse_press(case.get("press2"))
        frames = int(case["checkpoint_frame"])
        for frame in range(1, frames + 1):
            buttons0 = 0
            buttons1 = 0
            if press0 and frame >= press0[0]:
                buttons0 = libretro_to_md(press0[1])
            if press1 and frame >= press1[0]:
                buttons1 = libretro_to_md(press1[1])
            client.call("genesis_input", {"port": 0, "buttons": buttons0})
            client.call("genesis_input", {"port": 1, "buttons": buttons1})
            client.call("genesis_step", {"frames": 1})
        shot = client.call("genesis_screenshot")
        image = next(item for item in shot["content"] if item.get("type") == "image")
        png = base64.b64decode(image["data"])
        work = ROOT / "conformance" / "reports" / "work" / "mcp" / case["id"]
        work.mkdir(parents=True, exist_ok=True)
        png_path = work / "shot.png"
        png_path.write_bytes(png)
        width, height, rgb = read_png_rgb(png_path)
        return width, height, rgb, png_path
    finally:
        client.close()
