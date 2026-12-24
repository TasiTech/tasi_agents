# Build context: docker/ubuntu24.04. No project code or credentials are copied.
ARG UBUNTU_IMAGE=ubuntu:24.04
FROM ${UBUNTU_IMAGE} AS tools

ARG APT_MIRROR
RUN set -eu; \
    if [ -n "${APT_MIRROR:-}" ]; then \
        sed -i -E "s#https?://(archive.ubuntu.com/ubuntu|security.ubuntu.com/ubuntu|ports.ubuntu.com/ubuntu-ports)#${APT_MIRROR%/}#g" /etc/apt/sources.list.d/ubuntu.sources; \
    fi; \
    apt-get -o Acquire::Retries=3 -o APT::Update::Error-Mode=any update; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        python3 python3-dev python3-venv \
        build-essential cmake pkg-config libssl-dev libffi-dev libatomic1 \
        bash ca-certificates curl wget git openssh-client rsync \
        coreutils findutils grep gawk sed diffutils file less vim-tiny \
        jq ripgrep tree sqlite3 procps time \
        tar gzip bzip2 xz-utils zstd zip unzip; \
    python3 -m venv /opt/venv; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb

# A local copy of the official Node distribution is optional. Verify either source.
ENV NODE_VERSION=24.24.0
FROM tools AS node
COPY . /build-input/
RUN set -eu; \
    case "$(dpkg --print-architecture)" in \
      amd64) arch=x64; digest=e18f625c59096773a08eabc889e41a9b44a265478ca3ad36441b66f8216dde17 ;; \
      arm64) arch=arm64; digest=1d72b6c0f94bed300f455af7a57c373b1b899cf6768c51176b336a200db5de31 ;; \
      *) echo "Unsupported architecture" >&2; exit 1 ;; \
    esac; \
    name=node-v${NODE_VERSION}-linux-${arch}.tar.xz; \
    archive=/build-input/$name; \
    if [ ! -f "$archive" ]; then \
        archive=/tmp/$name; \
        curl -fsSL --retry 3 -o "$archive" "https://nodejs.org/dist/v${NODE_VERSION}/$name"; \
    fi; \
    echo "$digest  $archive" | sha256sum -c -; \
    mkdir -p /node; \
    tar -xJf "$archive" -C /node --strip-components=1 --no-same-owner; \
    ln -s node /node/bin/nodejs

FROM tools
COPY --from=node /node/ /usr/local/
RUN mkdir -p /workspace/.home && chown 65534:65534 /workspace /workspace/.home

ENV LANG=C.UTF-8 \
    HOME=/workspace/.home \
    PATH=/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 NPM_CONFIG_UPDATE_NOTIFIER=false
WORKDIR /workspace
USER 65534:65534
RUN python -c "import sys, ssl, sqlite3; assert sys.version_info[:2] == (3, 12)" \
    && python -m pip --version && node --version && npm --version && npx --version \
    && git --version && gcc --version && g++ --version && make --version
CMD ["/bin/bash"]
