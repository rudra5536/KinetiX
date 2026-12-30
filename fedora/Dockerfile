FROM fedora:45

RUN dnf install -y \
    pykickstart \
    git \
    nano \
    python3 \
    findutils \
    && dnf clean all

WORKDIR /kinetix

CMD ["/bin/bash"]
