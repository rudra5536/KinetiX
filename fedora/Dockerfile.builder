FROM fedora:45

RUN dnf5 install -y \
    livecd-tools \
    pykickstart \
    squashfs-tools \
    xorriso \
    grub2-tools \
    grub2-efi-x64 \
    shim-x64 \
    dracut-live \
    dosfstools \
    e2fsprogs \
    util-linux \
    findutils \
    python3 \
    && dnf5 clean all

WORKDIR /kinetix

CMD ["/bin/bash"]
