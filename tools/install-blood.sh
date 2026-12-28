#!/usr/bin/env bash
# Install Blood 0.0.25 from the verified GitHub release archives.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${BLOOD_VERSION:-$(awk -F'"' '/toolchain:/ { print $2; exit }' "${ROOT}/package.blood")}"
RELEASE_BASE="https://github.com/anomalyco/blood/releases/download/v${VERSION}"
PREFIX="${BLOOD_INSTALL_DIR:-${HOME}/.local/share/blood/${VERSION}}"
PINNED_KNOWN="0.0.25"

if [[ "${VERSION}" != "${PINNED_KNOWN}" ]]; then
  echo "install-blood.sh: no pinned SHA-256 hashes for Blood ${VERSION} (this script pins ${PINNED_KNOWN}); update the pinned= values in tools/install-blood.sh from the release SHA256SUMS.txt" >&2
  exit 1
fi

os="$(uname -s)"
arch="$(uname -m)"

case "${os}-${arch}" in
  Linux-x86_64)
    archive="blood-${VERSION}-linux-x86_64.tar.gz"
    pinned="0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84"
    ;;
  Linux-aarch64|Linux-arm64)
    archive="blood-${VERSION}-linux-arm64.tar.gz"
    pinned="68a0dd09f4386ee8a39c4120857e015fc94afa1830ca98341bb7a0fb294b2249"
    ;;
  Darwin-arm64)
    archive="blood-${VERSION}-macos-arm64.tar.gz"
    pinned="d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566"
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
