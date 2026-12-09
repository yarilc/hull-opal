# Proposal

## Why

The shipped `hull-opal` provider policy blocks HTTPS connections to the Atlassian MCP server at `mcp.atlassian.com:443`. Provider sessions need that connection when a user configures Rovo Dev to use Atlassian MCP.

## What Changes

- Add `mcp.atlassian.com:443` to the shipped `rovodev-account` profile, alongside `as.atlassian.com:443`, `api.atlassian.com:443`, and `api.statsig.com:443`.
- Use the existing TLS and proxy controls for the four exact destinations. The change provides network access for user-configured MCP clients.
- **BREAKING** for manually managed account policies carried forward with the new profile. Update the protected policy together with the agent profile because account policy validation requires all four hosts.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper` adds the Atlassian MCP endpoint to the exact HTTPS destinations in the shipped account profile.

## Impact

The wrapper-owned profile, shipped policy, launcher help, rendered documentation, and Rovo-specific tests need updates. The policy revision changes and qualification evidence is tied to the policy identity.
