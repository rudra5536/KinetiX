set -e
theme=/usr/share/sddm/themes/kinetix
mkdir -p "$theme" /etc/sddm.conf.d /usr/local/bin /usr/local/share/applications
tar -xzf /tmp/kinetix-access.tgz -C "$theme" --no-same-owner
rm -f /tmp/kinetix-access.tgz
chmod 755 "$theme"
chmod 644 "$theme"/*
printf '[Theme]\nCurrent=kinetix\n' >/etc/sddm.conf.d/zz-kinetix-theme.conf
cat > /usr/local/bin/kx-screens <<'KXPREVIEW'
#!/bin/sh
exec /usr/bin/python3 /usr/share/sddm/themes/kinetix/screen.py preview
KXPREVIEW
cat > /usr/local/bin/kx-lock <<'KXLOCK'
#!/bin/sh
exec /usr/bin/python3 /usr/share/sddm/themes/kinetix/screen.py lock
KXLOCK
chmod 755 /usr/local/bin/kx-screens /usr/local/bin/kx-lock
cat > /usr/local/share/applications/kinetix-screens.desktop <<'KXITEM'
[Desktop Entry]
Type=Application
Name=KinetiX Screen Preview
Comment=Press Space to switch between sign-in and lock screen designs
Exec=/usr/local/bin/kx-screens
Icon=preferences-desktop-theme
Categories=Settings;
KXITEM
command -v i3lock
command -v sddm
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 "$theme/screen.py" check
