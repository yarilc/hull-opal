# Proposal

## Why

Since `hull-ref-18`, the Rovo Dev plugin runtime lives in a guest cache scoped to each project and state scope, so a provider session in a new project starts with an empty cache. ACLI then downloads the plugin from `acli.atlassian.com:443`, which the shipped `rovodev-account` profile does not admit. The session stops with `error while fetching plugin details` after four denied attempts. The same denial occurs whenever Atlassian publishes a new plugin version: ACLI falls back to the cached runtime, but repeats the denied attempts on every launch.

## What Changes

- Add `acli.atlassian.com:443` to the shipped `rovodev-account` profile, alongside `as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443` and `mcp.atlassian.com:443`, and advance the policy revision.
- Keep the plugin details request on `api.atlassian.com:443`, which the profile already admits. No other destination is added: the spike recorded in `design.md` observed no redirect and no further host.
- Document the plugin download behavior that the operator now depends on in provider mode: the hourly update check, the download into the executable guest cache, its size per project and state scope, its repetition after an ACLI image update or under `HULL_OPAL_READONLY_STATE=1`, and the misleading error printed when the download host is denied.
- Record the outcome of the pending `hull-ref-18` follow-up that checked the plugin download into the guest cache: it failed in provider mode, and this change addresses that failure.
- **BREAKING** for protected policies carried forward from the four-host release: account policy validation requires every declared host, so a `rovodev-2026-12-09-v3` policy fails before the application starts. Update the protected policy together with the agent profile, then rerun qualification for the new policy identity.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper`: the `Restricted provider networking` requirement admits `acli.atlassian.com:443` as a fifth exact destination for the Rovo Dev plugin download, and the outdated-policy scenario rejects the previous four-host policy.

## Impact

- **Wrapper-owned files:** `agent/profile.json`, `agent/policies/default.json`, `agent/launcher.sh`, `docs/rovo-dev.md`, `docs/network-contract.md`, `docs/setup.md`, `AGENTS.md`, rendered `README.md` and `help/main.txt`, `tests/test_rovo_policy.py`, `tests/test_wrapper.py`, `docs/validation.md` and the `rovo-dev-wrapper` spec.
- **Shared files untouched:** no change to `hull-core`, `launcher/`, `network/`, `setup/` or the shared tests. `hull-core` names none of the Opal hosts.
- **Installations:** managed installations take the new bundled policy by rerunning setup from the updated checkout. Qualification evidence is bound to the policy identity and must be produced again.
- **Out of scope:** a guest cache for the plugin shared across projects (a `hull-core` storage change), preinstalling the plugin in the image, and admitting Sentry crash reporting (`o55978.ingest.us.sentry.io`), which stays denied as optional traffic.
