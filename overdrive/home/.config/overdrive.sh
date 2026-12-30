#!/bin/bash
exec >>"$HOME/kx-startup.log" 2>&1
date
prop() {
 xfconf-query -c "$1" -p "$2" -s "$4" 2>/dev/null || xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4"
}
for i in {1..90}; do
 pgrep -x xfce4-panel >/dev/null && break
 sleep 1
done
/usr/bin/python3 "$HOME/.local/share/kinetix/dock/repair.py" --auto
for i in {1..12}; do pgrep -x xfdesktop >/dev/null && break; sleep 1; done
if ! pgrep -x xfdesktop >/dev/null; then xfdesktop & sleep 3; fi
if [ ! -e "$HOME/.config/.overdrive-set" ]; then
 {
 xfconf-query -c xfce4-desktop -l | sed -n 's|/last-image$||p'
 xrandr --query | awk '/ connected/{print "/backdrop/screen0/monitor"$1"/workspace0"}'
 } | sort -u | while read -r key; do
   [[ "$key" == /backdrop/* ]] || continue
   prop xfce4-desktop "$key/image-style" int 5
   prop xfce4-desktop "$key/last-image" string "$HOME/.config/overdrive.png"
 done
 if [ -d /usr/share/icons/Papirus-Dark ]; then prop xsettings /Net/IconThemeName string Papirus-Dark; fi
 if [ -d /usr/share/themes/Arc-Dark/gtk-3.0 ]; then prop xsettings /Net/ThemeName string Arc-Dark; fi
 xfdesktop --reload
 xfconf-query -c xfce4-desktop -lv | grep -F "$HOME/.config/overdrive.png" && touch "$HOME/.config/.overdrive-set"
fi
pgrep -ax xfdesktop
