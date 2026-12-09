# Design

## Context

`agent/profile.json` declares the account host set used by the shared validator. `agent/policies/default.json` provides the protected policy used by the proxy. The validator requires every account policy to contain the declared HTTPS hosts and requires the named base profile to match that set exactly.

Atlassian documents `mcp.atlassian.com` as the hostname of its HTTPS MCP endpoint. Rovo Dev reads MCP server settings from the user's configuration. [Atlassian MCP endpoints](https://support.atlassian.com/atlassian-ai-gateway/docs/how-to-upgrade-from-atlassian-mcp-v1-to-atlassian-mcp-v2/) · [Rovo Dev MCP configuration](https://support.atlassian.com/rovo/docs/connect-to-an-mcp-server-in-rovo-dev-cli/)

## Goals / Non-Goals

Provide transport access to the configured endpoint through the existing provider proxy. MCP server selection and authorization remain part of the user's Rovo Dev configuration and Atlassian account flow.

## Decisions

- Add the hostname to the existing `rovodev-account` base profile so default provider sessions can reach it. A separate profile would require operators to select it before connecting.
- Update the four-host list in `agent/profile.json`, the four HTTPS destinations in `agent/policies/default.json`, and the help list in `agent/launcher.sh` together. Advance the policy revision and regenerate the profile-derived documentation and static help using the `hull-ref-12` family renderer.
- Use the existing exact-host CONNECT and TLS enforcement. The proxy checks the hostname and port, so MCP URL paths on that authority are governed by the server.

## Risks / Trade-offs

- A protected account policy from the current three-host release fails validation against the new profile. Document how to update the protected policy and test the failure through wrapper preflight.
- Qualification evidence is bound to the policy identity. Use the existing credential-free qualification path with the updated protected inputs. An authenticated MCP session can be verified separately by an authorized operator.

## Migration Plan

1. Use the existing release update or guided setup path to activate the matching profile and bundled policy. For a manually managed `HULL_OPAL_NETWORK_POLICY`, include the four HTTPS hosts in every account policy and use exactly those pairs in the `rovodev-account` base profile.
2. Run qualification with the new policy and verify that the wrapper selects the intended profile and reports all four hosts in help.
3. For rollback, restore the previous release and its matching protected policy. Let the existing qualification gate determine whether the restored inputs require a fresh run.
