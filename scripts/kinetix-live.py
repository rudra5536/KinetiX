#!/usr/bin/python3

import imgcreate
import subprocess
import runpy
import tempfile
import pathlib

KEY = "4F50A6114CD5C6976A7F1179655A4B02F577861E"

original_install = imgcreate.LiveImageCreator.install

def secure_install(self, *args, **kwargs):
    print("KinetiX: Preparing Fedora signing key...", flush=True)

    root = self._instroot

    key_data = subprocess.check_output(
        ["rpmkeys", "--export", KEY]
    )

    if not key_data.strip():
        raise RuntimeError("Fedora signing key unavailable")

    with tempfile.TemporaryDirectory() as temp:
        keyfile = pathlib.Path(temp) / "fedora45.asc"
        keyfile.write_bytes(key_data)

        subprocess.run(
            ["rpm", "--root", root, "--initdb"],
            check=True
        )

        subprocess.run(
            ["rpmkeys", "--root", root,
             "--import", str(keyfile)],
            check=True
        )

    result = subprocess.check_output(
        ["rpmkeys", "--root", root, "--list"],
        text=True
    )

    if KEY.lower() not in result.lower().replace(" ", ""):
        raise RuntimeError("Signing key verification failed")

    print("KinetiX: Fedora signing key imported!", flush=True)

    return original_install(self, *args, **kwargs)

imgcreate.LiveImageCreator.install = secure_install

runpy.run_path(
    "/usr/sbin/livecd-creator",
    run_name="__main__"
)
