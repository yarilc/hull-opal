# Proposal

## Why

The default `hull-opal` provider policy permits only `as.atlassian.com:443`, so Rovo Dev cannot reach the requested Atlassian API and Statsig endpoints in provider mode.

## What Changes

- Add `api.atlassian.com:443` and `api.statsig.com:443` to the shipped `rovodev-account` profile alongside `as.atlassian.com:443`.
- Apply the existing exact-host TLS and proxy controls to all three destinations. Keep the provider allowlist limited to those three host and port pairs.
- **BREAKING** for manually managed policies carried forward with the new profile. Update the protected policy alongside the agent profile because the validator requires the full host set for account authentication.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper` defines the default account profile's exact HTTPS destinations and the behavior of mismatched policies.

## Impact

The change affects the wrapper-owned profile, shipped policy, launcher help, rendered documentation, and Rovo-specific tests. The release update must use a matching profile and policy, and the changed policy identity requires fresh qualification.
