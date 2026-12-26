#!/usr/bin/env bash
# Fetch, verify, and build the pinned Genesis Plus GX libretro oracle.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ORACLE_DIR="${ROOT}/conformance/oracle"
SRC_DIR="${ORACLE_DIR}/src"
BUILD_DIR="${ORACLE_DIR}/build"
ARCHIVE="${ORACLE_DIR}/genesis-plus-gx.tar.gz"
COMMIT="5d0164bc3f6795c84bc1f0035554743d14604acc"
ARCHIVE_SHA="d8999bce1aee68488f95e02e21b2000406cc91611768c93c84a4aa9925e78b90"
URL="https://github.com/libretro/Genesis-Plus-GX/archive/${COMMIT}.tar.gz"
CORE_SO="${ORACLE_DIR}/genesis_plus_gx_libretro.so"
DRIVER="${ORACLE_DIR}/gpgx_oracle"

mkdir -p "${SRC_DIR}" "${BUILD_DIR}"

if [[ ! -f "${ARCHIVE}" ]]; then
  curl -fL --retry 4 --retry-delay 2 -o "${ARCHIVE}.tmp" "${URL}"
  mv "${ARCHIVE}.tmp" "${ARCHIVE}"
fi

actual="$(sha256sum "${ARCHIVE}" | awk '{ print $1 }')"
if [[ "${actual}" != "${ARCHIVE_SHA}" ]]; then
  echo "oracle: Genesis Plus GX archive SHA-256 ${actual} != ${ARCHIVE_SHA}" >&2
  exit 1
fi

if [[ ! -f "${SRC_DIR}/Makefile.libretro" ]]; then
  rm -rf "${SRC_DIR}"
  mkdir -p "${SRC_DIR}"
  tar -xzf "${ARCHIVE}" -C "${SRC_DIR}" --strip-components=1
fi

if [[ ! -f "${CORE_SO}" ]]; then
  make -C "${SRC_DIR}" -f Makefile.libretro -j"$(nproc)" \
    platform=unix \
    FRONTEND_SUPPORTS_RGB565=1 \
    HAVE_CHD=0 \
    HAVE_CDROM=0
  built="$(find "${SRC_DIR}" -name 'genesis_plus_gx_libretro.so' | head -n 1)"
  if [[ -z "${built}" ]]; then
    echo "oracle: libretro core was not produced" >&2
    exit 1
  fi
  cp "${built}" "${CORE_SO}"
fi

cc -O2 -Wall -Wextra -Werror -std=c11 \
  -o "${DRIVER}" \
  "${ORACLE_DIR}/gpgx_oracle.c" \
  -ldl

echo "oracle: built ${CORE_SO} and ${DRIVER}"
