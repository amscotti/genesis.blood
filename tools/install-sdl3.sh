#!/usr/bin/env bash
# Fetch, verify, and install the pinned SDL 3.4.22 desktop library.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PREFIX="${SDL3_INSTALL_DIR:-${ROOT}/third_party/sdl3}"
VERSION="3.4.22"
ARCHIVE_NAME="SDL3-${VERSION}.tar.gz"
URL="https://github.com/libsdl-org/SDL/releases/download/release-${VERSION}/${ARCHIVE_NAME}"
PINNED="60311d7eb782ba4db8dcf29c01c25e04071973a464a31dd96016dcdbe3ec9427"
CACHE="${ROOT}/third_party/cache"
SRC="${ROOT}/third_party/SDL3-${VERSION}"
BUILD="${ROOT}/third_party/sdl3-build"

mkdir -p "${CACHE}" "${PREFIX}"

if [[ -f "${PREFIX}/lib/libSDL3.so" || -f "${PREFIX}/lib/libSDL3.dylib" || -f "${PREFIX}/lib/libSDL3.a" ]] && [[ -f "${PREFIX}/include/SDL3/SDL.h" ]]; then
  if [[ -f "${PREFIX}/VERSION" ]] && [[ "$(cat "${PREFIX}/VERSION")" == "${VERSION}" ]]; then
    echo "${PREFIX}"
    exit 0
  fi
fi

archive="${CACHE}/${ARCHIVE_NAME}"
if [[ ! -f "${archive}" ]]; then
  curl -fL --retry 4 --retry-delay 2 -o "${archive}.tmp" "${URL}"
  mv "${archive}.tmp" "${archive}"
fi

actual="$(sha256sum "${archive}" | awk '{ print $1 }')"
if [[ "${actual}" != "${PINNED}" ]]; then
  echo "install-sdl3.sh: SDL archive SHA-256 ${actual} != ${PINNED}" >&2
  exit 1
fi

if [[ ! -f "${SRC}/CMakeLists.txt" ]]; then
  rm -rf "${SRC}"
  tar -xzf "${archive}" -C "${ROOT}/third_party"
fi

cmake -S "${SRC}" -B "${BUILD}" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
  -DSDL_SHARED=ON \
  -DSDL_STATIC=OFF \
  -DSDL_TESTS=OFF \
  -DSDL_TEST_LIBRARY=OFF \
  -DSDL_EXAMPLES=OFF
jobs="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)"
cmake --build "${BUILD}" -j"${jobs}"
cmake --install "${BUILD}"
printf '%s\n' "${VERSION}" > "${PREFIX}/VERSION"
echo "${PREFIX}"
