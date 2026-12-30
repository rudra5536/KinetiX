#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

RAM="${1:-2048}"
CPU="${2:-2}"
ISO="iso/KinetiX.iso"
DISK="build/vm/kinetix.qcow2"

echo "================================"
echo "    KinetiX Virtual Machine"
echo "================================"
echo "RAM: $RAM MB"
echo "CPU: $CPU cores"
echo "Acceleration: TCG"

ARGS=(
    -name KinetiX
    -machine q35
    -accel tcg,thread=multi
    -cpu max
    -smp "$CPU"
    -m "$RAM"
    -drive "file=$DISK,format=qcow2,if=virtio"
    -vga std
    -display none
    -vnc 127.0.0.1:0
    -nic user,model=virtio-net-pci
    -device qemu-xhci
    -device usb-tablet
)

if [[ -f "$ISO" ]]; then
    echo "KinetiX ISO detected!"
    ARGS+=(-cdrom "$ISO" -boot once=d)
else
    echo "No ISO found. Starting firmware test."
fi

exec qemu-system-x86_64 "${ARGS[@]}"
