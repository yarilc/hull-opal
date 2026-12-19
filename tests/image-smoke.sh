#!/usr/bin/env bash
# Run through wrapper shell mode with synthetic state and the shipped image.
set -Eeuo pipefail
[[ $(id -u) != 0 ]]
for tool in acli bash git python3 curl jq tar file findmnt grep sed less nano; do
    command -v "$tool" >/dev/null
done
# OpenSpec comes from the operator toolchain library, not from the image.
if command -v openspec >/dev/null; then
    printf 'Unexpected tool in the image: openspec\n' >&2
    exit 1
fi
acli --version
acli --help >/dev/null
# Rovo Dev help is available before authentication; other rovodev help is not.
acli rovodev auth login --help >/dev/null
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

# The Rovo Dev plugin directory must be traversable and writable by the
# non-root caller: a root-owned 0700 parent copied up from the image would make
# the bind-mounted path unreachable. Direct image smoke runs use the ephemeral
# home, so create the path here; wrapper sessions mount it from the project's
# executable native Linux guest cache.
mkdir -p /hull-home/.local/share/acli
[[ -d /hull-home/.local/share/acli && -w /hull-home/.local/share/acli ]]
plugin_sentinel=/hull-home/.local/share/acli/.image-smoke-plugin-sentinel
touch "$plugin_sentinel"
rm -f "$plugin_sentinel"

# In wrapper sessions the plugin directory is a separate read/write bind
# mount and must permit native plugin execution. The direct image smoke below
# keeps /hull-home noexec, so check exec only when the path is its own mount.
plugin_source=$(findmnt --noheadings --output SOURCE --target /hull-home/.local/share/acli)
home_source=$(findmnt --noheadings --output SOURCE --target /hull-home)
if [[ $plugin_source != "$home_source" ]]; then
    plugin_options=$(findmnt --noheadings --output OPTIONS --target /hull-home/.local/share/acli)
    [[ ",$plugin_options," != *",noexec,"* ]]
    plugin_exec=/hull-home/.local/share/acli/.image-smoke-exec
    printf '#!/bin/sh\nprintf exec-ok\n' > "$plugin_exec"
    chmod 700 "$plugin_exec"
    [[ "$("$plugin_exec")" == exec-ok ]]
    rm -f "$plugin_exec"
else
    printf 'Plugin storage is on the ephemeral home; exec is checked in shared-state runtime tests.\n'
fi

# Build-time acli and npm steps must leave no root-owned state in the image.
[[ ! -e /hull-home/.npm ]]

# The official binary is native and matches the container architecture. No
# extra runtime libraries are needed because the pinned artifact is static.
case $(uname -m) in
    x86_64) expected='x86-64' ;;
    aarch64) expected='aarch64' ;;
    *) printf 'unsupported image architecture: %s\n' "$(uname -m)" >&2; exit 1 ;;
esac
acli_file=$(file /usr/local/bin/acli)
grep -qi "$expected" <<< "$acli_file"
linkage=$(ldd /usr/local/bin/acli 2>&1 || true)
grep -qi 'not a dynamic executable' <<< "$linkage"

# Shared isolation: read-only root and noexec temporary storage in every mode.
root_options=$(findmnt --noheadings --output OPTIONS --target /)
grep -Eq '(^|,)ro(,|$)' <<< "$root_options"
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
