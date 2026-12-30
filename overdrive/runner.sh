#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build iso
df -h . /var/lib/docker
sudo modprobe loop || true
sudo losetup -f
# Resolve the local FROM chain used in the original Codespace.
make_layer() {
    local file=$1 tag=$2 parent
    if (( ${#FUNCNAME[@]} > 5 )); then echo "Circular Dockerfile dependency"; exit 1; fi
    parent=$(awk 'toupper($1)=="FROM"{print $2;exit}' "$file")
    case "$parent" in
      kinetix-builder:45)
        if [[ -f fedora/Dockerfile.builder ]]; then
          make_layer fedora/Dockerfile.builder "$parent"
        elif [[ -f fedora/Dockerfile.build ]]; then
          make_layer fedora/Dockerfile.build "$parent"
        else
          make_layer overdrive/Dockerfile.builder "$parent"
        fi ;;
      kinetix-dev:45)
        if [[ -f fedora/Dockerfile.dev ]]; then make_layer fedora/Dockerfile.dev "$parent"
        else make_layer fedora/Dockerfile "$parent"; fi ;;
    esac
    docker build -t "$tag" -f "$file" fedora/
}
make_layer fedora/Dockerfile.iso kinetix-iso:45
docker build -t kinetix-iso:45 -f overdrive/boot/Dockerfile overdrive/boot/
docker run --rm kinetix-iso:45 bash -ec 'for tool in livecd-creator ksvalidator xorriso losetup; do command -v "$tool"; done'
python3 -u overdrive/build.py
image=$(cat build/xfce-last.txt)
(cd "$(dirname "$image")" && sha256sum -c "$(basename "$image").sha256")
# Copy the Docker-owned ISO into the artifact directory.
mkdir -p build/artifacts
cp --reflink=auto -- "$image" build/artifacts/KinetiX.iso
(cd build/artifacts && sha256sum KinetiX.iso > KinetiX.iso.sha256)
