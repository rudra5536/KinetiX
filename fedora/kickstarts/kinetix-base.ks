# =========================================
# KinetiX OS
# Version 0.1 Alpha - Velocity
# Fedora 45
# =========================================

lang en_US.UTF-8
keyboard us
timezone Etc/UTC --utc

selinux --enforcing
firewall --enabled

network --bootproto=dhcp --device=link --activate

services --enabled="NetworkManager,bluetooth"

%packages
@core

# Linux kernel
kernel
kernel-modules
kernel-modules-extra
linux-firmware

# System utilities
sudo
bash
nano
curl
wget2
git
unzip
zip
tar
htop
pciutils
usbutils
fastfetch

# Networking
NetworkManager
NetworkManager-wifi
bluez

# Audio
pipewire
pipewire-pulseaudio
wireplumber
alsa-utils

# Graphics
mesa-dri-drivers
mesa-vulkan-drivers
vulkan-loader
vulkan-tools

# Gaming
gamemode
mangohud

# Memory optimization
zram-generator-defaults

# Hardware detection
python3

# Application management
flatpak

%end
