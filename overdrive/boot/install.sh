set -eu
cd /tmp/kx-boot
mkdir -p /usr/share/plymouth/themes/kinetix
cp kinetix/* /usr/share/plymouth/themes/kinetix/
plymouth-set-default-theme kinetix
test "$(plymouth-set-default-theme)" = kinetix
set -- /usr/lib/modules/*/vmlinuz
test "$#" -eq 1 && test -f "$1" || { echo 'Expected one live kernel'; exit 1; }
kernel=$(basename "$(dirname "$1")")
dracut --force --no-hostonly --no-hostonly-cmdline --add "plymouth dmsquash-live" /tmp/kx-boot/live.img "$kernel"
lsinitrd /tmp/kx-boot/live.img > /tmp/kx-boot/contents.txt
for f in kinetix.script mark.png glow.png dash.png name.png; do
 grep -F "themes/kinetix/$f" /tmp/kx-boot/contents.txt || exit 1
done
grep -F 'plymouth/script.so' /tmp/kx-boot/contents.txt || exit 1
grep -F 'dmsquash-live' /tmp/kx-boot/contents.txt || exit 1
cd /
