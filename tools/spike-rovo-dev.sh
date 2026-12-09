#!/usr/bin/env bash
# Portable, credential-free diagnostic spike for Atlassian Rovo Dev CLI.
#
# Usage: bash tools/spike-rovo-dev.sh --report-dir DIR [options]
#
# The script never uses the operator's normal ACLI or Rovo Dev state. It creates
# a disposable home inside the operator-selected report directory and downloads
# the official architecture-specific binary there. It has three explicit levels:
# default (version/help only), --observe-startup (bounded unauthenticated start)
# and --authenticated (interactive login, separately authorized by the operator).
#
# The report contains only allowlisted metadata. It excludes environment dumps,
# process arguments, configuration contents, request paths, headers, response
# bodies and credential values.
set -Eeuo pipefail

# shellcheck disable=SC2034
readonly SPIKE_NAME='rovo-dev-spike'
readonly DEFAULT_URL_BASE='https://acli.atlassian.com/linux/latest'

usage() {
    cat <<'EOF'
Usage: bash tools/spike-rovo-dev.sh --report-dir DIR [options]

Collect reproducible, credential-free evidence about the official Atlassian
ACLI / Rovo Dev CLI on a disposable Linux account.

Options:
  --report-dir DIR       Required. Private directory for the binary, disposable
                         home, observations and report.json (created 0700).
  --observe-startup      Add a bounded unauthenticated first-start probe.
  --authenticated        Add interactive `acli rovodev auth login` and a
                         first-start probe. Requires separate operator consent.
  --timeout SECONDS      Bound each first-start probe (default: 20).
  -h, --help             Show this help and exit.

Environment (diagnostic overrides, not wrapper variables):
  HULL_SPIKE_ACLI_BIN    Use an existing CLI binary instead of downloading one.
  HULL_SPIKE_ACLI_URL    Override the download URL base (default:
                         https://acli.atlassian.com/linux/latest).

Levels are independent: default mode never starts Rovo Dev or account login.
--observe-startup never starts account login. Only --authenticated can invoke
login, and login output stays on the operator's terminal.
EOF
}

fail() {
    printf 'spike-rovo-dev: %s\n' "$*" >&2
    exit 2
}

report_dir=''
level=0
startup_timeout=20
while (($#)); do
    case "$1" in
        --report-dir)
            (($# >= 2)) || fail '--report-dir needs a directory'
            report_dir=$2
            shift 2
            ;;
        --observe-startup)
            level=1
            shift
            ;;
        --authenticated)
            level=2
            shift
            ;;
        --timeout)
            (($# >= 2)) || fail '--timeout needs seconds'
            startup_timeout=$2
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            fail "unknown option: $1 (try --help)"
            ;;
    esac
done

[[ -n $report_dir ]] || fail '--report-dir is required (try --help)'
[[ $startup_timeout =~ ^[1-9][0-9]*$ ]] || fail '--timeout must be a positive integer'
for tool in python3 curl sha256sum timeout stat; do
    command -v "$tool" >/dev/null || fail "$tool is required"
done

helper=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)/spike_rovo_dev.py
[[ -f $helper ]] || fail "missing helper: $helper"

mkdir -p -- "$report_dir"
chmod 700 -- "$report_dir"
report_dir=$(CDPATH='' cd -- "$report_dir" && pwd -P)
spike_home=$report_dir/home
mkdir -p -- "$spike_home"
chmod 700 -- "$spike_home"

case $(uname -m) in
    x86_64|amd64) arch=amd64 ;;
    aarch64|arm64) arch=arm64 ;;
    *) fail "unsupported architecture: $(uname -m)" ;;
esac

acli_bin=${HULL_SPIKE_ACLI_BIN:-}
if [[ -n $acli_bin ]]; then
    [[ -x $acli_bin ]] || fail "HULL_SPIKE_ACLI_BIN is not executable: $acli_bin"
    acli_bin=$(CDPATH='' cd -- "$(dirname -- "$acli_bin")" && pwd -P)/$(basename -- "$acli_bin")
    download_url='(local override)'
    binary_sha256=$(sha256sum -- "$acli_bin" | awk '{print $1}')
    http_code='local'
else
    url_base=${HULL_SPIKE_ACLI_URL:-$DEFAULT_URL_BASE}
    download_url=$url_base/acli_linux_${arch}/acli
    acli_bin=$report_dir/acli
    curl --fail --silent --show-error --location \
        --output "$acli_bin" \
        --write-out '%{http_code} %{size_download}\n' \
        -- "$download_url" > "$report_dir/download.status"
    chmod 700 -- "$acli_bin"
    http_code=$(awk '{print $1}' "$report_dir/download.status")
    binary_sha256=$(sha256sum -- "$acli_bin" | awk '{print $1}')
fi

# Only allowlisted command metadata is kept. Help output is redacted by the
# report helper; application output from start/login is never copied to it.
run_probe() {
    local name=$1
    shift
    local status=0
    HOME=$spike_home "$@" >"$report_dir/${name}.out" 2>"$report_dir/${name}.err" || status=$?
    printf '%s\n' "$status" > "$report_dir/${name}.status"
}

run_probe version "$acli_bin" --version
run_probe help_root "$acli_bin" --help
run_probe help_rovodev "$acli_bin" rovodev --help
run_probe help_auth "$acli_bin" auth --help
run_probe help_login "$acli_bin" rovodev auth login --help
run_probe help_config "$acli_bin" rovodev config --help

python3 -I "$helper" snapshot --home "$spike_home" --output "$report_dir/state.before.json"

start_observer() {
    python3 -I "$helper" observer \
        --port-file "$report_dir/observer.port" \
        --log "$report_dir/observer.log" \
        >"$report_dir/observer.out" 2>"$report_dir/observer.err" &
    observer_pid=$!
    for _ in $(seq 1 100); do
        [[ -s $report_dir/observer.port ]] && break
        kill -0 "$observer_pid" 2>/dev/null || fail 'observer exited before binding'
        sleep 0.05
    done
    [[ -s $report_dir/observer.port ]] || fail 'observer did not bind a loopback port'
    observer_port=$(<"$report_dir/observer.port")
}

stop_observer() {
    if [[ -n ${observer_pid:-} ]]; then
        kill "$observer_pid" 2>/dev/null || true
        wait "$observer_pid" 2>/dev/null || true
        observer_pid=''
    fi
}

trap stop_observer EXIT

bounded_start() {
    local name=$1
    local status=0
    HOME=$spike_home \
    HTTPS_PROXY="http://127.0.0.1:$observer_port" \
    HTTP_PROXY="http://127.0.0.1:$observer_port" \
    ALL_PROXY="http://127.0.0.1:$observer_port" \
    https_proxy="http://127.0.0.1:$observer_port" \
    http_proxy="http://127.0.0.1:$observer_port" \
    all_proxy="http://127.0.0.1:$observer_port" \
    NO_PROXY='' no_proxy='' \
    timeout --signal=TERM --kill-after=2s "$startup_timeout" \
        "$acli_bin" rovodev </dev/null >"$report_dir/${name}.out" 2>"$report_dir/${name}.err" || status=$?
    printf '%s\n' "$status" > "$report_dir/${name}.status"
}

if ((level >= 1)); then
    start_observer
    bounded_start startup
    python3 -I "$helper" snapshot --home "$spike_home" --output "$report_dir/state.after.json"
    stop_observer
fi

if ((level == 2)); then
    printf 'spike-rovo-dev: boundary: authenticated mode starts an interactive account login now.\n' >&2
    printf 'spike-rovo-dev: login output is not copied into the report; do not paste codes into it.\n' >&2
    start_observer
    if [[ -t 0 ]]; then
        HOME=$spike_home "$acli_bin" rovodev auth login
    else
        HOME=$spike_home "$acli_bin" rovodev auth login </dev/null
    fi
    printf '%s\n' "$?" > "$report_dir/login.status"
    bounded_start authenticated_start
    python3 -I "$helper" snapshot --home "$spike_home" --output "$report_dir/state.authenticated.json"
    stop_observer
fi

python3 -I "$helper" report \
    --report-dir "$report_dir" \
    --level "$level" \
    --arch "$arch" \
    --url "$download_url" \
    --http-code "$http_code" \
    --sha256 "$binary_sha256" \
    --output "$report_dir/report.json"

printf 'spike-rovo-dev: report written to %s/report.json\n' "$report_dir"
