#!/usr/bin/env bash

set -e

cd /workspaces/KinetiX

export HOME="$PWD/build/desktop"
export DISPLAY=:88
export XDG_RUNTIME_DIR="$HOME/runtime"
export XDG_CURRENT_DESKTOP=XFCE
export XDG_SESSION_TYPE=x11

unset DBUS_SESSION_BUS_ADDRESS
unset SESSION_MANAGER
unset WAYLAND_DISPLAY

mkdir -p "$HOME/.config" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"

echo "Starting KinetiX Overdrive Desktop..."

exec xvfb-run -n 88 \
  -s "-screen 0 1440x900x24 -nolisten tcp" \
  dbus-run-session -- bash -c '
    x11vnc -display :88 \
      -localhost \
      -rfbport 5902 \
      -forever \
      -shared \
      -nopw \
      -noxdamage &

    exec xfce4-session
  '
