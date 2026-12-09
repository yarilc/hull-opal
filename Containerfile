# Image inputs are pinned. Update them only through the documented maintenance
# procedure (docs/validation.md): ACLI_VERSION must equal the version recorded
# in agent/policies/default.json `tested.cli`. The floating `latest` URL is
# never used here; each architecture has a versioned artifact and digest.
FROM docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb

ARG TARGETARCH
ARG ACLI_VERSION=1.3.42-stable
ARG ACLI_SHA256_AMD64=140d0a3a688cec7e1aa209a3592b129669ce983109da063c3539b4a930021967
ARG ACLI_SHA256_ARM64=5342418e889b5f90f7d6f7c66ecb8049f3d2429eaddbf0913cb78682139010b7
ARG OPENSPEC_VERSION=2.3.0

ENV DEBIAN_FRONTEND=noninteractive \
    HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev \
    EDITOR=nano \
    VISUAL=nano \
    HOME=/hull-home

# Debian packages are fetched only over verified HTTPS, so builds need no
# outbound port 80. The slim base has no ca-certificates, so the pinned base's
# Node.js root certificates verify the fetches until Debian ca-certificates is
# installed. With host CA trust enabled, the selected bundle arrives as the
# optional build-ca secret (never stored in a layer) and is appended for
# TLS-intercepting networks. The temporary bundle stays readable by apt's _apt
# user and is removed in this step.
RUN --mount=type=secret,id=build-ca,required=false \
    node -e 'process.stdout.write(require("tls").rootCertificates.join("\n") + "\n")' \
        > /tmp/apt-bootstrap-ca.pem \
    && if [ -s /run/secrets/build-ca ]; then cat /run/secrets/build-ca >> /tmp/apt-bootstrap-ca.pem; fi \
    && sed -i 's|^URIs: http://|URIs: https://|' /etc/apt/sources.list.d/debian.sources \
    && apt-get -o Acquire::https::CAInfo=/tmp/apt-bootstrap-ca.pem update \
    && apt-get -o Acquire::https::CAInfo=/tmp/apt-bootstrap-ca.pem install --no-install-recommends -y \
        bash \
        bzip2 \
        bubblewrap \
        ca-certificates \
        coreutils \
        curl \
        diffutils \
        file \
        findutils \
        gawk \
        git \
        grep \
        jq \
        less \
        nano \
        patch \
        podman \
        procps \
        python3 \
        ripgrep \
        sed \
        tar \
        unzip \
        util-linux \
        xz-utils \
        zip \
    && rm -f /tmp/apt-bootstrap-ca.pem \
    && echo 'unset historylog' >> /etc/nanorc \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /root/.npm \
    && mkdir -p /hull-home /workspace \
    && chmod 1777 /hull-home

# Select exactly one architecture, verify its recorded digest before installing,
# and perform non-credentialed version/help checks in the same layer.
RUN set -eu; \
    case "$TARGETARCH" in \
        amd64) sha="$ACLI_SHA256_AMD64" ;; \
        arm64) sha="$ACLI_SHA256_ARM64" ;; \
        *) printf 'unsupported ACLI architecture: %s\n' "$TARGETARCH" >&2; exit 1 ;; \
    esac; \
    url="https://acli.atlassian.com/linux/$ACLI_VERSION/acli_${ACLI_VERSION}_linux_${TARGETARCH}.tar.gz"; \
    curl --fail --silent --show-error --location "$url" --output /tmp/acli.tar.gz; \
    printf '%s  /tmp/acli.tar.gz\n' "$sha" | sha256sum --check --status; \
    tar -xzf /tmp/acli.tar.gz -C /tmp; \
    install -o root -g root -m 0755 "/tmp/acli_${ACLI_VERSION}_linux_${TARGETARCH}/acli" /usr/local/bin/acli; \
    rm -rf /tmp/acli.tar.gz "/tmp/acli_${ACLI_VERSION}_linux_${TARGETARCH}"; \
    /usr/local/bin/acli --version; \
    /usr/local/bin/acli --help > /dev/null; \
    /usr/local/bin/acli rovodev auth login --help > /dev/null; \
    rm -rf /hull-home && mkdir -m 1777 /hull-home

RUN npm install --global --omit=dev --ignore-scripts "@fission-ai/openspec@${OPENSPEC_VERSION}" \
    && rm -rf /hull-home \
    && mkdir -m 1777 /hull-home

WORKDIR /workspace
COPY network/relay.py network/mux.py network/revisions.py /opt/hull-egress/
ENTRYPOINT ["acli"]
