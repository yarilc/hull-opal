# Design

## Context

See `proposal.md` for the motivation. `agent/profile.json` declares the account host set (`auth.account.hosts`) that the shared validator requires in every account policy; the named base profile in `agent/policies/default.json` must match it exactly, and `agent/launcher.sh` mirrors it in `AGENT_POLICY_HOSTS`. `tests/test_alignment.py` checks the three agree. The README and `help/main.txt` render the host list from the profile with the `hull-ref-19` renderer. The protected policy identity (revision plus content digest) binds qualification evidence.

ACLI keeps the plugin runtime in `.local/share/acli/<acli-version>/plugin/rovodev`, which the shared core mounts from the executable guest cache of the project and state scope (`native.cache_dirs`). The previous plugin persistence change (`persist-acli-plugin-data`) left the plugin download destinations out of scope, and its diagnostic ran in `unrestricted` mode.

### Spike: ACLI plugin download destinations and update behavior (2026-12-18)

**Questions.** Which destinations does ACLI `1.3.42-stable` need to install the Rovo Dev plugin? Does the download require authentication? Where does the package land? How often does ACLI check for a new plugin, and what happens when the check or the download fails?

**Environment.** A Claude Code session on WSL2 (Linux 6.18.58.1, x86_64) with unrestricted outbound HTTPS through a corporate network, outside any Hull session. The official artifact was downloaded from `https://acli.atlassian.com/linux/1.3.42-stable/acli_1.3.42-stable_linux_amd64.tar.gz` and matched the `Containerfile` digest `140d0a3a…021967`. Every run used a disposable `HOME` and a cleared environment (`env -i`), with `HTTPS_PROXY` pointing at a local observing proxy. To pass ACLI's local login gate without real credentials, the proxy intercepted TLS with a disposable CA trusted only by the ACLI process (`SSL_CERT_FILE`), answered the token check `GET api.atlassian.com/acli/api/v1/user/claims` with a synthetic `{"accountId": …}`, and forwarded every other request to the real upstream. The proxy logged method, host, path, status and size, and no header values. It denied chosen hosts to mimic a Hull policy. The helper scripts were session scratch and are not part of the repository.

**Commands.**

```bash
# Plugin details: public endpoint, no credentials
curl -H 'X-App-Os: linux' -H 'X-App-Arch: amd64' -H 'X-App-Version: 1.3.42-stable' \
    https://api.atlassian.com/acli/api/v1/plugin/rovodev
curl -I https://acli.atlassian.com/plugins/rovodev/linux/amd64/202612.18.1/rovodev.zip
# Each ACLI probe, with the synthetic login in the disposable home:
env -i HOME=<disposable> TMPDIR=<disposable> PATH=/usr/bin:/bin SSL_CERT_FILE=<bundle+CA> \
    HTTPS_PROXY=http://127.0.0.1:<port> acli rovodev --version
```

**Results.**

| Probe | Observation |
| --- | --- |
| Plugin details | `GET api.atlassian.com/acli/api/v1/plugin/rovodev`, no `Authorization` header, returns `version`, `checksum`, `minimumSupportedAcliVersion` and `downloadUrl`. On 2026-12-18 the version was `202612.18.1`, published at 01:22 UTC. |
| Package | `downloadUrl` is `https://acli.atlassian.com/plugins/rovodev/linux/<arch>/<version>/rovodev.zip` for `amd64` and `arm64`: 198,471,124 bytes, CloudFront and S3, no redirect, no credentials. |
| Four-host policy, cold cache | `Downloading new Rovo Dev version...`, four denied `acli.atlassian.com:443` attempts at 0, +1, +2 and +4 s, `✗ Error: error while fetching plugin details`. This matches the operator's provider session report. |
| `acli.atlassian.com:443` admitted, cold cache | Download and extraction in 79 s, `Rovo Dev CLI: 202612.18.1`. Destinations: `api.atlassian.com`, `acli.atlassian.com`, `as.atlassian.com` and `api.statsig.com`, all in the proposed profile. |
| Download location | `plugin/rovodev-temp-<id>/rovodev.zip` next to the extracted files, then renamed to `plugin/rovodev`. `TMPDIR` stayed empty. Peak use about 0.9 GB, 720 MB after extraction. |
| Update check | Only when `plugin/rovodev/metadata.json` is older than about one hour: no check at 58 minutes, a check at 62 minutes. A successful check rewrites `metadata.json`. `run` and `--version` behave alike. |
| Newer version published, download denied | ACLI falls back to the cached runtime and the session starts after the four denied attempts (about 7 s). `metadata.json` is not rewritten, so every later launch repeats them. |
| Details endpoint unavailable (synthetic 503) | Immediate fallback to the cached runtime. |
| Not logged in | Every `acli rovodev` subcommand stops at the local login gate before any plugin request. |
| Bundled content | The package already contains its tree-sitter grammars (373 MB). No runtime grammar download was observed. |

Real-account login and an authenticated Rovo Dev request were not part of the spike. They remain separately authorized operator verification.

## Goals / Non-Goals

**Goals:**

- Let a provider session install and update the Rovo Dev plugin through the existing exact-host CONNECT boundary.
- Keep every profile, policy, launcher, help and documentation source in agreement, and keep shared files byte-identical to `hull-ref-19`.

**Non-Goals:**

- Changing the plugin's storage class or sharing it across projects.
- Controlling which plugin version ACLI selects. ACLI and Atlassian's details endpoint keep that role.

## Decisions

### Decision 1: Admit `acli.atlassian.com:443` in the existing `rovodev-account` base profile

Every default provider session needs the plugin runtime, so the destination belongs in the base profile. The host set in `agent/profile.json`, the destinations in `agent/policies/default.json` and `AGENT_POLICY_HOSTS` in `agent/launcher.sh` change together. The new host goes last, so the existing order stays.

Alternatives considered:

- *A separate profile.* Operators would have to select it before a first session works, and the base profile would keep failing in every new project.
- *A wildcard such as `*.atlassian.com`.* The shared validator rejects wildcards, and the spike showed that one exact host suffices.
- *Preinstalling the plugin in the image.* The package is anonymous, but a new version appears often and ACLI downloads it at its next hourly check. The host would still be needed, and the image would grow by about 0.9 GB.
- *A warm-up step in `unrestricted` mode, or a trusted plugin cache shared across projects.* The first moves the download outside the policy without removing the update path. The second is a `hull-core` storage change and stays a possible later change.

### Decision 2: Advance the policy revision to `rovodev-2026-12-18-v4` and refresh its evidence fields

The revision change gives the new destination set its own identity, so the qualification gate requires fresh evidence. `sources` adds the plugin details endpoint, and `tested` records the spike above and keeps authenticated use as operator follow-up.

### Decision 3: Document the plugin download contract in the Rovo Dev guide

`docs/rovo-dev.md` gains the facts operators depend on: the provenance of the fifth destination, the hourly check, the package size per project and state scope, the repeat downloads after an ACLI image update (the cache path includes the ACLI version) and in every `HULL_OPAL_READONLY_STATE=1` session, the fallback to a cached runtime, and the misleading `error while fetching plugin details` that a denied download host produces. `docs/network-contract.md`, `docs/setup.md` and `AGENTS.md` repeat only the host list and point to the guide.

### Decision 4: Verify the destination set with the existing synthetic tests

`tests/test_rovo_policy.py` and `tests/test_wrapper.py` assert the five exact pairs, reject the four-host `v3` policy in both the validator and the wrapper preflight, and keep the earlier three-host and port cases. No test downloads the real plugin. The spike above is the evidence for the network behavior, and real sessions are follow-up.

## Risks / Trade-offs

- [CONNECT admits the whole authority] → A session can fetch any object that `acli.atlassian.com` serves, including other ACLI and plugin versions, into an executable cache. This is Atlassian-published content that the session already runs, and container isolation is unchanged. The guide states the scope, as it does for `api.statsig.com` and `mcp.atlassian.com`.
- [Another approved destination for data] → Request paths and timing reach one more Atlassian-operated service. This is the documented limit of destination filtering, and the host set stays exact.
- [`downloadUrl` is chosen by the server] → If Atlassian moves packages to another host, warm caches keep working through the fallback, while cold caches fail with denials that name the new host. That requires a new explicit policy decision, and the guide says so.
- [Download volume] → About 198 MB per project and state scope, again after each plugin release, after `--hull-cache prune`, after the Podman Machine is recreated, after an ACLI image update, and in every read-only-state session. The guide states the cost, and a shared cache stays out of scope.
- [Synthetic login in the spike] → The login gate was passed with a synthetic token, so traffic after a real login was not observed. As for the earlier destinations, an authenticated provider session in a new project stays separately authorized operator follow-up.
- [Protected policies from the previous release stop working] → See the migration plan. The failure happens before the application starts and names the missing host.

## Migration Plan

1. Rerun setup from the updated checkout so the managed installation takes the matching profile and bundled policy. For a manually managed `HULL_OPAL_NETWORK_POLICY`, add `acli.atlassian.com:443` to every account policy and use exactly the five pairs in the `rovodev-account` base profile.
2. Run qualification for the new policy identity, as setup does before activation, and check that `--hull-help` lists five hosts.
3. In a project whose provider session failed with `error while fetching plugin details`, start a provider session: the plugin downloads into the project's guest cache.
4. To roll back, restore the previous release and its matching protected policy, and let the qualification gate decide whether fresh evidence is needed. Cold caches then fail again as before.
