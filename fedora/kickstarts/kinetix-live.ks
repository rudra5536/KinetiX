# ====================================
# KinetiX OS 0.1 Alpha
# Codename: Velocity
# Fedora 45 Live Desktop
# ====================================

lang en_US.UTF-8
keyboard us
timezone Etc/UTC --utc

selinux --enforcing
firewall --enabled

network --bootproto=dhcp --device=link --activate

rootpw --lock

services --enabled="NetworkManager,bluetooth"

repo --name=fedora --baseurl=https://download.fedoraproject.org/pub/fedora/linux/releases/45/Everything/x86_64/os/
repo --name=updates --baseurl=https://download.fedoraproject.org/pub/fedora/linux/updates/45/Everything/x86_64/

part / --size=10240 --fstype=ext4

%packages
@^lxqt-desktop-environment
@core
lxqt-x11-session
xorg-x11-server-Xorg
openbox
grub2-efi-x64-cdboot
grub2-pc-modules
grub2-common

kernel
kernel-modules
kernel-modules-extra
linux-firmware

dracut-live
grub2-efi-x64
shim-x64
grub2-tools

NetworkManager
NetworkManager-wifi
bluez

pipewire
pipewire-pulseaudio
wireplumber

mesa-dri-drivers
mesa-vulkan-drivers
vulkan-loader
vulkan-tools

gamemode
mangohud

zram-generator-defaults

python3
pciutils
usbutils
fastfetch
htop
nano
sudo
flatpak
sddm

%end

%post --erroronfail

# Create the live desktop account
useradd -m -s /bin/bash gamer

# KinetiX identification
mkdir -p /etc/kinetix

echo "KinetiX OS" > /etc/kinetix/name
echo "0.1.0-alpha" > /etc/kinetix/version
echo "Velocity" > /etc/kinetix/codename

echo "kinetix" > /etc/hostname

# Enable graphical desktop
systemctl set-default graphical.target
systemctl enable sddm.service

# Live session automatic login
mkdir -p /etc/sddm.conf.d

cat > /etc/sddm.conf.d/kinetix.conf << 'SDDM'
[Autologin]
User=gamer
Session=lxqt.desktop
SDDM

%end
