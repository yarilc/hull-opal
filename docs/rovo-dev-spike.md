# Rovo Dev diagnostic spike

`tools/spike-rovo-dev.sh` is a portable, credential-free tool for collecting
evidence about the official Atlassian ACLI and its `rovodev` command before the
`hull-opal` runtime contract is finalized. It runs on a disposable Linux
account and does not require Podman or a container wrapper.

## Prerequisites

- Linux on AMD64 (`x86_64`) or ARM64 (`aarch64`/`arm64`).
- Bash, Python 3, `curl`, `sha256sum`, `stat`, `timeout` and standard Unix tools.
- Outbound HTTPS to `acli.atlassian.com` for the default download. No account,
  API token, CA change or Atlassian login is needed.
- An operator-selected report directory on a local, private filesystem. The
  script creates it and the disposable home inside it with mode `0700`.

The script never reads the operator's normal ACLI, Rovo Dev or OpenSpec state.
`HOME` is replaced with `<report-dir>/home` for every probe.

## Levels

All levels are independent and must be selected explicitly.

| Invocation | What it does | Login? |
| --- | --- | --- |
| `--report-dir DIR` | Downloads the architecture-specific official binary, verifies version and help output, and snapshots disposable-home metadata. | No |
| `--report-dir DIR --observe-startup` | Adds a bounded first-start probe with stdin detached and a loopback CONNECT observer. | No |
| `--report-dir DIR --authenticated` | Prints a boundary notice, runs an interactive `acli rovodev auth login`, then repeats the bounded start and snapshots. | Yes, interactive |

Options:

- `--report-dir DIR` (required): private directory for the binary, disposable
  home, observations and `report.json`.
- `--observe-startup`: opt in to the unauthenticated first-start probe.
- `--authenticated`: opt in to interactive login. Requires separate operator
  authorization; login output stays on the terminal.
- `--timeout SECONDS`: bound for each first-start probe (default `20`).
- `-h`, `--help`: print this option list.

`HULL_SPIKE_ACLI_BIN` substitutes an existing executable (used by the synthetic
tests); `HULL_SPIKE_ACLI_URL` overrides the download URL base. Neither variable
changes the opt-in levels.

A credential-free example with the fake CLI used by the tests:

```bash
HULL_SPIKE_ACLI_BIN=/path/to/fake-acli \
  bash tools/spike-rovo-dev.sh --report-dir /tmp/rovo-dev-example \
  --observe-startup --timeout 2
```

## Report contents and confidentiality

`report.json` contains an allowlisted summary only:

- tool level, container architecture, download status and binary SHA-256;
- CLI version and help output, with values redacted, plus command exit statuses;
- state metadata (relative path, type, mode, owner, size) before and after;
- process **names** and listening socket address/port pairs;
- requested CONNECT authorities and connection results;
- an explicit `host_discovery: "inconclusive"` when no proxied traffic was seen.

It excludes environment dumps, process arguments, configuration contents,
request paths, headers, response bodies, file hashes of credential stores and
authenticated login output. The loopback observer forwards encrypted bytes
without inspecting them and logs only the requested `host:port`; non-CONNECT
methods are rejected and counted without recording their target. When the CLI
ignores the proxy variables, absence of traffic means *inconclusive*, not
"no destinations".

Transfer only `report.json` back to the workspace. Do not copy the disposable
home, configuration files, terminal scrollback or raw observer traffic.

## Limitations

- Proxy observation sees only clients that honor `HTTPS_PROXY`/`ALL_PROXY`. A
  CLI that connects directly, uses a different proxy setting or caches a
  session will be invisible; a separate authorized probe in an isolated network
  namespace is needed for direct traffic or DNS.
- An unauthenticated probe cannot prove authenticated account flows. Only an
  operator who explicitly selects `--authenticated` can add that evidence.
- Help output shows declared flags, not guaranteed behavior. A new CLI version
  requires a repeated spike and a policy review before the image is updated.
