#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "======================================"
echo "        KinetiX OS ISO Builder"
echo "        Velocity 0.1 Alpha"
echo "======================================"

mkdir -p iso build

KS="$PWD/fedora/kickstarts/kinetix-live.ks"

if [[ ! -f "$KS" ]]; then
    echo "ERROR: Kickstart missing"
    exit 1
fi

echo "Checking available storage..."
df -h .

echo "Validating Kickstart..."

docker run --rm \
    -v "$KS:/config.ks:ro" \
    kinetix-iso:45 \
    ksvalidator /config.ks

echo "Starting ISO creation..."

docker run --rm \
    -v "$PWD/scripts/kinetix-live.py:/kinetix-live.py:ro" \
    --privileged \
    -v "$KS:/config.ks:ro" \
    -v "$PWD/iso:/output" \
    -w /output \
    kinetix-iso:45 \
    bash -euc '
        echo "Checking free loop device..."
        losetup -f

        echo "Building KinetiX..."

        python3 /kinetix-live.py \
            --config=/config.ks \
            --fslabel=KinetiX \
            --title="KinetiX OS" \
            --product="KinetiX" \
            --releasever=45 \
            --tmpdir=/var/tmp \
            --compression-type=zstd \
            --verbose

        test -s /output/KinetiX.iso

        xorriso -indev /output/KinetiX.iso \
            -report_el_torito plain
    ' 2>&1 | tee build/iso-build.log

echo "Generating checksum..."

cd iso
sha256sum KinetiX.iso > KinetiX.iso.sha256

echo "======================================"
echo "       KinetiX ISO GENERATED!"
echo "======================================"

ls -lh KinetiX.iso
cat KinetiX.iso.sha256
