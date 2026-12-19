# Proposal

## Why

`hull-opal` pins ACLI and the Rovo Dev entry point 1.3.42-stable. Upstream has published newer Linux releases that can be taken once the admission and provider compatibility evidence is current.

## What Changes

- Move ACLI and the Rovo Dev entry point from `1.3.42-stable` to 1.3.43-stable after the wrapper's static and runtime comparison, subject to the update admission policy.
- Update `ACLI_VERSION` and per-architecture archive SHA-256 values in `Containerfile`. Bind the selected CLI, evidence and revision to `agent/policies/default.json` and refresh the wrapper's current notes, changelog and parity record.
- Link the wrapper's existing pinned-input procedure to the family admission policy.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-opal`. The wrapper owns its CLI inputs, provider policy and evidence. The existing narrower traffic policy covers Rovo Dev and its plugin download. Upgrading the CLI also changes the build and qualification identity.
- On an authorized operator host, perform the maintenance rebuild and setup or qualification as applicable, and record authenticated and interactive behavior separately. Sync the wrapper-owned parity row using the family procedure.
