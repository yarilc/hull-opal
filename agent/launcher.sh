# Rovo Dev agent part for the shared launcher core (launcher/core.sh). It
# mirrors agent/profile.json and agent/policies/default.json; tests/test_alignment.py
# compares them. The core sources this file: it reads the AGENT_* data and hook
# outputs and defines the core state the hooks read.
# shellcheck shell=bash disable=SC2034,SC2154
AGENT_NAME=hull-opal
AGENT_DISPLAY_NAME='Rovo Dev'
AGENT_WRAPPER=hull-opal.sh
AGENT_ENV_PREFIX=HULL_OPAL
AGENT_LABEL_NAMESPACE=io.hull-opal
AGENT_IMAGE=localhost/hull-opal
AGENT_PROXY_IMAGE=localhost/hull-opal-egress
AGENT_HOME=/hull-home
AGENT_COMMAND=acli
AGENT_EXEC=/usr/local/bin/acli
AGENT_CONFIG_DIR_ENV=HULL_OPAL_CONFIG_DIR
AGENT_CONFIG_HOME=.rovodev
AGENT_SHARED_DIRS=(.config/acli .local/share/acli)
AGENT_PRIVATE_SHARED_DIRS=1
AGENT_APPROVAL_BYPASS_ENV=HULL_OPAL_YOLO
AGENT_EXEC_TMP=0
AGENT_INSTALL_FILES=()
AGENT_CREDENTIALS=(rovodev-account=)
AGENT_POLICY_HOSTS=("rovodev-account=as.atlassian.com api.atlassian.com api.statsig.com mcp.atlassian.com")
AGENT_SESSION_ENV=()
AGENT_RESTRICTED_ENV=()
# No evidence-backed optional-traffic switches: provider traffic is denied by
# policy rather than disabled through unverified CLI flags.
AGENT_PROVIDER_ENV=()
AGENT_UNSET_ENV=()
AGENT_RESERVED_ENV=()

# The physical opted-in global skills directory, set by agent_validate.
rovodev_agents_dir=''

rovodev_opt_in() {
    local variable=$1 path=$2 resolved
    [[ ${!variable:-} == 1 ]] || return 0
    resolved=$(cd -- "$path" 2>/dev/null && pwd -P) && [[ $path == /* && -d $resolved ]] \
        || { printf '%s: %s=1 but the directory does not exist: %s\n' "$AGENT_NAME" "$variable" "$path" >&2; return 1; }
    printf '%s' "$resolved"
}

# Runs before any engine query or state operation.
agent_validate() {
    local mode=${1:-}
    rovodev_agents_dir=$(rovodev_opt_in HULL_OPAL_AGENTS_DIR "${HOME:-}/.agents") || return 1
    :
}

# Global skills are never mounted by default and stay read-only when enabled.
agent_mounts() {
    local home=$2
    [[ -z $rovodev_agents_dir ]] || agent_mount_specs+=("ro:$rovodev_agents_dir:$home/.agents")
}

# Rovo Dev's --yolo belongs to `run`, not to the `rovodev` parent command. The
# core places bypass arguments immediately after the command prefix, so the
# approval hook selects the flag only for a bare session or an explicit leading
# `run`; the command hook supplies that prefix and consumes the explicit `run`.
rovodev_yolo_run=0

agent_approval_bypass() {
    if ((${#args[@]} == 0)) || [[ ${args[0]} == run ]]; then
        rovodev_yolo_run=1
        agent_bypass_args=(--yolo)
    fi
}

# Every application invocation follows the protected acli rovodev prefix;
# shell mode never calls this hook.
agent_command_args() {
    local prefix=(rovodev)
    if ((rovodev_yolo_run)); then
        prefix+=(run)
        if ((${#args[@]})) && [[ ${args[0]} == run ]]; then
            args=("${args[@]:1}")
        fi
    fi
    agent_mode_args=("${prefix[@]}")
}
