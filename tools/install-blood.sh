#!/usr/bin/env bash
# Install Blood 0.0.23 from the verified GitHub release archives.
set -euo pipefail

VERSION="0.0.23"
RELEASE_BASE="https://github.com/anomalyco/blood/releases/download/v${VERSION}"
PREFIX="${BLOOD_INSTALL_DIR:-${HOME}/.local/share/blood/${VERSION}}"

os="$(uname -s)"
arch="$(uname -m)"

case "${os}-${arch}" in
  Linux-x86_64)
    archive="blood-${VERSION}-linux-x86_64.tar.gz"
    pinned="22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a"
    ;;
  Linux-aarch64|Linux-arm64)
    archive="blood-${VERSION}-linux-arm64.tar.gz"
    pinned="d91624e00ac7560d213b17b6e0e44bd147710971a15a4fbd6985bf6efb506d7e"
    ;;
  Darwin-arm64)
    archive="blood-${VERSION}-macos-arm64.tar.gz"
    pinned="f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355"
    ;;
  *)
    echo "install-blood.sh: unsupported platform ${os}-${arch}" >&2
    exit 1
    ;;
esac

if [[ -x "${PREFIX}/blood" ]]; then
  installed="$("${PREFIX}/blood" version 2>/dev/null || true)"
  if [[ "${installed}" == blood\ ${VERSION}* ]]; then
    echo "${PREFIX}/blood"
    exit 0
  fi
fi

tmpdir="$(mktemp -d)"
cleanup() { rm -rf "${tmpdir}"; }
trap cleanup EXIT

curl -fsSL -o "${tmpdir}/SHA256SUMS.txt" "${RELEASE_BASE}/SHA256SUMS.txt"
curl -fsSL -o "${tmpdir}/${archive}" "${RELEASE_BASE}/${archive}"

sums_hash="$(awk -v name="${archive}" '$2 == name { print $1 }' "${tmpdir}/SHA256SUMS.txt")"
if [[ -z "${sums_hash}" ]]; then
  echo "install-blood.sh: ${archive} is missing from SHA256SUMS.txt" >&2
  exit 1
fi
if [[ "${sums_hash}" != "${pinned}" ]]; then
  echo "install-blood.sh: SHA256SUMS.txt hash ${sums_hash} does not match pinned ${pinned}" >&2
  exit 1
fi

actual="$(sha256sum "${tmpdir}/${archive}" | awk '{ print $1 }')"
if [[ "${actual}" != "${pinned}" ]]; then
  echo "install-blood.sh: archive SHA-256 ${actual} does not match pinned ${pinned}" >&2
  exit 1
fi
if ! grep -q "${pinned}  ${archive}" "${tmpdir}/SHA256SUMS.txt"; then
  echo "install-blood.sh: SHA256SUMS.txt does not list the pinned digest for ${archive}" >&2
  exit 1
fi

mkdir -p "${PREFIX}"
tar -xzf "${tmpdir}/${archive}" -C "${PREFIX}"
if [[ ! -x "${PREFIX}/blood" ]]; then
  echo "install-blood.sh: extracted archive is missing the blood binary" >&2
  exit 1
fi

echo "${PREFIX}/blood"
