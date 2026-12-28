#!/usr/bin/env bash
# Package build/genesis plus its pinned SDL3 library into a release archive,
# so the shipped binary runs without a system SDL3 install.
# Usage: tools/package-release.sh <archive-name>
# Writes dist/<archive-name>/, <archive-name>.tar.gz, and SHA256SUMS.txt.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

name="${1:?usage: tools/package-release.sh <archive-name>}"
if [[ ! "$name" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || [[ "$name" == *".."* ]]; then
  echo "package-release: invalid archive name '$name'" >&2
  exit 1
fi
if [[ ! -x build/genesis ]]; then
  echo "build/genesis is missing; run ./dev build" >&2
  exit 1
fi

rm -rf "dist/$name" "$name.tar.gz" SHA256SUMS.txt
mkdir -p "dist/$name"
cp build/genesis README.md "dist/$name/"
sdl_license=""
for cand in "$ROOT/third_party/sdl3/share/licenses/SDL3/LICENSE.txt" "$ROOT"/third_party/SDL3-*/LICENSE.txt "$ROOT"/third_party/sdl3/LICENSE.txt; do
  if [[ -f "$cand" ]]; then
    sdl_license="$cand"
    break
  fi
done
if [[ -n "$sdl_license" ]]; then
  cp "$sdl_license" "dist/$name/LICENSE-SDL3.txt"
else
  echo "error: SDL3 LICENSE.txt not found under third_party/; refusing to package without license attribution" >&2
  exit 1
fi

copy_sdl() {
  local src="$1" dst="$2"
  if [[ ! -e "$src" ]]; then
    echo "SDL3 library not found at $src (run ./dev build first)" >&2
    exit 1
  fi
  cp -L "$src" "$dst"
}

case "$(uname -s)" in
  Darwin)
    copy_sdl "$ROOT/third_party/sdl3/lib/libSDL3.0.dylib" "dist/$name/libSDL3.0.dylib"
    chmod u+w "dist/$name/libSDL3.0.dylib"
    install_name_tool -id "@loader_path/libSDL3.0.dylib" "dist/$name/libSDL3.0.dylib"
    if otool -L "build/genesis" | grep -q "$ROOT"; then
      install_name_tool -change "$ROOT/third_party/sdl3/lib/libSDL3.0.dylib" "@rpath/libSDL3.0.dylib" "dist/$name/genesis" 2>/dev/null || true
    fi
    install_name_tool -delete_rpath "$ROOT/third_party/sdl3/lib" "dist/$name/genesis" 2>/dev/null || true
    install_name_tool -delete_rpath '$ORIGIN' "dist/$name/genesis" 2>/dev/null || true
    codesign --force --sign - "dist/$name/libSDL3.0.dylib" "dist/$name/genesis" >/dev/null 2>&1 || true
    if otool -L "dist/$name/genesis" | grep -q "$ROOT"; then
      echo "bundled binary still references the build-tree SDL3" >&2
      exit 1
    fi
    if otool -l "dist/$name/genesis" | grep -q "$ROOT"; then
      echo "bundled binary still has a build-tree rpath" >&2
      exit 1
    fi
    ;;
  Linux)
    arch="$(uname -m)"
    if [[ "$arch" == "x86_64" || "$arch" == "aarch64" || "$arch" == "arm64" ]]; then
      copy_sdl "$ROOT/third_party/sdl3/lib/libSDL3.so.0" "dist/$name/libSDL3.so.0"
    else
      echo "unsupported Linux architecture: $arch" >&2
      exit 1
    fi
    if command -v patchelf >/dev/null 2>&1; then
      patchelf --set-rpath '$ORIGIN' "dist/$name/genesis"
    fi
    if ! env -u LD_LIBRARY_PATH "dist/$name/genesis" --version >/dev/null 2>&1; then
      if ldd "dist/$name/genesis" 2>/dev/null | grep -q "not found"; then
        echo "bundled binary has unresolved libraries (install patchelf and retry)" >&2
        exit 1
      fi
    fi
    ;;
  *)
    echo "unsupported platform: $(uname -s)" >&2
    exit 1
    ;;
esac

# The dynamic linker loads SDL3 before main runs, so this also proves the
# bundled library resolves. Smoke-test a copy outside the build tree with a
# scrubbed environment so a broken rpath cannot hide behind LD_LIBRARY_PATH.
smoke_pkg="$(mktemp -d)"
cp -a "dist/$name" "$smoke_pkg/pkg"
env -u LD_LIBRARY_PATH -u DYLD_LIBRARY_PATH "$smoke_pkg/pkg/genesis" --version >/dev/null
rm -rf "$smoke_pkg"
"dist/$name/genesis" --version >/dev/null
smoke_dir="$(mktemp -d)"
python3 - "$smoke_dir/smoke.md" <<'PY'
import pathlib, struct, sys
data = bytearray(0x400)
def put(at, blob): data[at:at+len(blob)] = blob
def p32(at, v): put(at, struct.pack('>I', v))
def p16(at, v): put(at, struct.pack('>H', v))
p32(0, 0x00FFFE00); p32(4, 0x200)
put(0x100, b"SEGA MEGA DRIVE ")
put(0x120, b"GENESIS BLOOD SMOKE".ljust(48, b' '))
put(0x150, b"GENESIS BLOOD SMOKE".ljust(48, b' '))
p16(398, 0x1234)
p32(420, 0x3FF); p32(424, 0x00FF0000); p32(428, 0x00FFFFFF)
put(496, b"JUE".ljust(16, b'\0'))
put(0x200, b'\x60\xfe')
pathlib.Path(sys.argv[1]).write_bytes(bytes(data))
PY
env -u LD_LIBRARY_PATH -u DYLD_LIBRARY_PATH "dist/$name/genesis" --headless --frames 2 --checkpoint 2 "$smoke_dir/smoke.md" >/dev/null
rm -rf "$smoke_dir"

# Deterministic archive: fixed timestamps and modes, explicit sorted file
# list, headerless gzip.
find "dist/$name" -type f -exec touch -t 202001010000.00 {} +
chmod 755 "dist/$name/genesis" "dist/$name"/libSDL3.* 2>/dev/null || true
chmod 644 "dist/$name"/README.md "dist/$name"/LICENSE-SDL3.txt 2>/dev/null || true
touch -t 202001010000.00 "dist/$name"
file_list="$(cd dist && find "$name" -type f | LC_ALL=C sort)"
# shellcheck disable=SC2086
tar --format=ustar --numeric-owner -cf - -C dist $file_list | gzip -n > "$name.tar.gz"
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum "$name.tar.gz" > SHA256SUMS.txt
else
  shasum -a 256 "$name.tar.gz" > SHA256SUMS.txt
fi
echo "wrote $name.tar.gz and SHA256SUMS.txt"
