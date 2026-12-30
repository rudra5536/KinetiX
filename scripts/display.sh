#!/usr/bin/env bash

echo "Starting KinetiX browser display..."
echo "Open forwarded port 6080"

exec websockify \
  --web=/usr/share/novnc \
  127.0.0.1:6080 \
  127.0.0.1:5900
