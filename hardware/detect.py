#!/usr/bin/env python3

import os
import platform
import subprocess
import argparse
import json
import shutil


def get_ram():
    with open("/proc/meminfo") as file:
        for line in file:
            if line.startswith("MemTotal:"):
                return round(int(line.split()[1]) / 1048576, 2)
    raise RuntimeError("Unable to detect RAM")


def get_cpu():
    with open("/proc/cpuinfo") as file:
        for line in file:
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    return platform.machine()


def get_gpu():
    if not shutil.which("lspci"):
        return ["Detection unavailable"]

    result = subprocess.run(
        ["lspci"],
        capture_output=True,
        text=True
    )

    devices = [
        line for line in result.stdout.splitlines()
        if any(x in line.lower() for x in
               ["vga compatible", "3d controller",
                "display controller"])
    ]

    return devices or ["No visible GPU"]


def recommend_profile(ram, threads):
    if ram >= 15 and threads >= 4:
        return "ultra"
    elif ram >= 5.5 and threads >= 2:
        return "standard"
    return "lite"


PROFILES = {
    "lite": {
        "desktop": "LXQt",
        "effects": "Minimal",
        "zram": "Enabled"
    },
    "standard": {
        "desktop": "XFCE",
        "effects": "Balanced",
        "zram": "Enabled"
    },
    "ultra": {
        "desktop": "KDE Plasma",
        "effects": "Full",
        "zram": "Optional"
    }
}


def main():
    parser = argparse.ArgumentParser(
        description="KinetiX Hardware Detection Engine"
    )

    parser.add_argument(
        "--profile",
        choices=["auto", "lite", "standard", "ultra"],
        default="auto"
    )

    parser.add_argument("--ram", type=float)
    parser.add_argument("--threads", type=int)
    parser.add_argument("--json", action="store_true")

    args = parser.parse_args()

    ram = args.ram if args.ram is not None else get_ram()
    threads = (
        args.threads if args.threads is not None
        else os.cpu_count() or 1
    )

    if ram <= 0 or threads <= 0:
        parser.error("RAM and threads must be positive")

    recommended = recommend_profile(ram, threads)

    selected = (
        recommended if args.profile == "auto"
        else args.profile
    )

    data = {
        "os": "KinetiX",
        "version": "0.1.0-alpha",
        "architecture": platform.machine(),
        "cpu": get_cpu(),
        "threads": threads,
        "ram_gib": ram,
        "gpu": get_gpu(),
        "recommended": recommended,
        "selected": selected,
        "settings": PROFILES[selected],
        "simulation": (
            args.ram is not None or
            args.threads is not None
        )
    }

    if args.json:
        print(json.dumps(data, indent=4))
        return

    print("\n⚡ KinetiX OS — Velocity")
    print("Hardware Detection Engine v0.1\n")

    print(f"CPU          : {data['cpu']}")
    print(f"Threads      : {threads}")
    print(f"RAM          : {ram} GiB")
    print(f"Architecture : {data['architecture']}")

    for gpu in data["gpu"]:
        print(f"GPU          : {gpu}")

    print(f"\nRecommended  : {recommended.upper()}")
    print(f"Selected     : {selected.upper()}")

    for key, value in PROFILES[selected].items():
        print(f"{key.title():13}: {value}")

    if data["simulation"]:
        print("\nSimulation mode enabled")

    if ram < 1.75:
        print("\nWarning: Below minimum RAM target")

    print("\nDetection complete!\n")


if __name__ == "__main__":
    main()
