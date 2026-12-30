FROM fedora:45
RUN dnf5 install -y livecd-tools pykickstart squashfs-tools xorriso lorax grub2-tools grub2-pc-modules syslinux isomd5sum util-linux e2fsprogs dosfstools dracut-live && dnf5 clean all
WORKDIR /kinetix
