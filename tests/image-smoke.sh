#!/usr/bin/env bash
# Run through wrapper shell mode with synthetic state and the shipped image.
set -Eeuo pipefail
[[ $(id -u) != 0 ]]
for tool in acli openspec bash git python3 curl jq tar file findmnt grep sed less nano; do
    command -v "$tool" >/dev/null
done
acli --version
acli --help >/dev/null
# Rovo Dev help is available before authentication; other rovodev help is not.
acli rovodev auth login --help >/dev/null
openspec --version
python3 --version
nano --version >/dev/null
[[ "$EDITOR" == nano && "$VISUAL" == nano ]]
[[ "$HOME" == /hull-home && "$HULL_OPAL_CONFIG_DIR" == /hull-home/.rovodev ]]
mkdir -p "$HULL_OPAL_CONFIG_DIR"
[[ -w "$HULL_OPAL_CONFIG_DIR" && -w /tmp && ! -w /usr ]]

# Shared-state ACLI configuration must be traversable and writable by the
# non-root caller: a root-owned 0700 /hull-home/.config copied up from the
# image would make this directory unreachable even when bind-mounted.
[[ -d /hull-home/.config/acli && -w /hull-home/.config/acli ]]
sentinel=/hull-home/.config/acli/.image-smoke-sentinel
touch "$sentinel"
rm -f "$sentinel"
# Build-time acli and npm steps must leave no root-owned state in the image.
[[ ! -e /hull-home/.npm ]]

# The official binary is native and matches the container architecture. No
# extra runtime libraries are needed because the pinned artifact is static.
case $(uname -m) in
    x86_64) expected='x86-64' ;;
    aarch64) expected='aarch64' ;;
    *) printf 'unsupported image architecture: %s\n' "$(uname -m)" >&2; exit 1 ;;
esac
file /usr/local/bin/acli | grep -qi "$expected"
linkage=$(ldd /usr/local/bin/acli 2>&1 || true)
grep -qi 'not a dynamic executable' <<< "$linkage"

# Shared isolation: read-only root and noexec temporary storage in every mode.
findmnt --noheadings --output OPTIONS --target / | grep -Eq '(^|,)ro(,|$)'
for path in /tmp /run /var/tmp /hull-home; do
    options=$(findmnt --noheadings --output OPTIONS --target "$path")
    for flag in nosuid nodev noexec; do
        [[ ",$options," == *",$flag,"* ]]
    done
done

# Debian package sources stay on verified HTTPS; the build-time trust bootstrap is gone.
sources=/etc/apt/sources.list.d/debian.sources
uris=$(grep -E '^URIs:' "$sources")
[[ -n "$uris" ]]
if grep -Ev '^URIs:([[:space:]]+https://[^[:space:]]+)+[[:space:]]*$' <<< "$uris"; then
    printf 'Debian package source is not HTTPS.\n' >&2
    exit 1
fi
[[ ! -e /tmp/apt-bootstrap-ca.pem ]]
[[ -s /etc/ssl/certs/ca-certificates.crt ]]
touch /tmp/acli-image-smoke
printf 'Image smoke checks passed.\n'
