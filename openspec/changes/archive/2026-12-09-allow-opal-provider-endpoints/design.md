# Design

## Context

`agent/profile.json` supplies the account host set to the shared policy validator. The validator requires account policies to include those hosts and requires the named base profile to match the declared HTTPS destinations exactly. `agent/policies/default.json` supplies the destinations used by the proxy. Guided setup selects the policy bundled with the installed release.

The original credential-free spike recorded `as.atlassian.com:443`. The two additions come from the requested policy decision. The workspace snapshot of Atlassian's cloud allowlisting guidance lists both names in broader product contexts. Runtime use by the pinned Rovo Dev CLI remains an operator verification item. [Atlassian Cloud allowlisting guidance](https://support.atlassian.com/organization-administration/docs/ip-addresses-and-domains-for-atlassian-cloud-products/)

## Goals / Non-Goals

The design scope is the wrapper-owned destination declarations, the installed policy, and their operator-facing documentation. It uses the TLS and CONNECT enforcement provided by the shared `hull-ref-12` components.

## Decisions

- Extend the existing `rovodev-account` base profile so default provider sessions can use both endpoints. A separate operator-selected profile would leave the default sessions with the original allowlist.
- Update the account host list in `agent/profile.json` and the matching entries in `agent/policies/default.json` together. Use port 443 for each exact hostname and advance the policy revision. Keep the existing account method and `disable_optional_traffic: true`, which the shared policy schema requires. Leave the existing ACLI startup environment in place so the CLI continues to control when it contacts an approved host.
- Keep the space-separated host list in `agent/launcher.sh` aligned with the profile. Regenerate the README and static help with the family renderer at `hull-ref-12`. Update `docs/rovo-dev.md` and `AGENTS.md` to describe the shipped allowlist, and retain the original one-host observation as historical evidence.

## Risks / Trade-offs

- A CONNECT allowlist grants HTTPS access at hostname and port granularity. TLS carries requests to any application route served under each approved authority, including Statsig feature or event endpoints if the client calls them. Document that scope and use exact hostnames with the existing TLS checks.
- A release paired with a protected policy from before this change fails validation. Ship and activate the updated profile and policy together. Cover stale policy rejection, the full accepted destination set, and rejection of an undeclared host and a different port in wrapper-owned tests.
- Qualification evidence is bound to the policy identity. Use the existing qualification workflow after the update. Keep authenticated endpoint checks in separately authorized operator verification.

## Migration Plan

1. Use the existing guided setup or release upgrade path to activate the matching profile and bundled policy. For a manually managed `HULL_OPAL_NETWORK_POLICY`, review and update its account profiles before using it with the new release. Account profiles must include the three HTTPS hosts, and the `rovodev-account` base profile must contain exactly those three entries.
2. Run the existing qualification path with the updated protected inputs. Verify policy validation and wrapper behavior without credentials. Record any separately authorized Rovo Dev account checks in `docs/validation.md`.
3. If rollback is needed, restore the previous release and its matching protected policy as a pair, and let the existing qualification gate determine whether the restored inputs require a fresh run.
