#!/usr/bin/env bash

echo "Applying KinetiX Overdrive..."

setprop() {
    xfconf-query -c "$1" -p "$2" -s "$4" 2>/dev/null ||
    xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4"
}

# Dark theme
setprop xsettings /Net/ThemeName string Arc-Dark

# Icons
setprop xsettings /Net/IconThemeName string Papirus-Dark

# Typography
setprop xsettings /Gtk/FontName string "Inter 10"

# Window decorations
setprop xfwm4 /general/theme string Arc-Dark
setprop xfwm4 /general/title_font string "Inter Bold 10"

# Lightweight performance configuration
setprop xfwm4 /general/use_compositing bool false
setprop xsettings /Gtk/EnableAnimations bool false

# Clean desktop
setprop xfce4-desktop /desktop-icons/style int 0

# Wallpaper
WALL="/workspaces/KinetiX/overdrive/skel/.config/overdrive.png"

if [ -f "$WALL" ]; then
    for KEY in $(xfconf-query -c xfce4-desktop -l | grep '/last-image$'); do
        xfconf-query -c xfce4-desktop -p "$KEY" -s "$WALL"
    done
    xfdesktop --reload
else
    echo "Overdrive wallpaper missing"
fi

echo "Overdrive styling applied."
