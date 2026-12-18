# Spec Delta

## MODIFIED Requirements

### Requirement: Restricted provider networking

Provider sessions SHALL admit only verified Rovo Dev and account destinations recorded in the protected policy. The shipped `rovodev-account` profile SHALL admit exactly `as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443`, `mcp.atlassian.com:443`, and `acli.atlassian.com:443`. A required destination that cannot be represented safely SHALL stop the launch with actionable guidance. The wrapper SHALL NOT fall back to unrestricted networking.

#### Scenario: Verified provider destination

- **WHEN** the selected policy contains an exact hostname and port observed or documented for the selected Rovo Dev account flow
- **THEN** provider networking permits that destination subject to the shared TLS and proxy controls

#### Scenario: Shipped profile allows the three HTTPS destinations

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `as.atlassian.com:443`, `api.atlassian.com:443`, or `api.statsig.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to host and port pairs outside the shipped profile

#### Scenario: Shipped profile allows the Atlassian MCP HTTPS destination

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `mcp.atlassian.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to `mcp.atlassian.com` on any other port under that profile

#### Scenario: Shipped profile allows the Rovo Dev plugin download destination

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `acli.atlassian.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to `acli.atlassian.com` on any other port under that profile

#### Scenario: Plugin runtime download with an empty guest cache

- **WHEN** a provider session using the shipped `rovodev-account` profile starts with an empty plugin runtime guest cache, or after Atlassian publishes a newer plugin version
- **THEN** the plugin details request to `api.atlassian.com:443` and the plugin package download from `acli.atlassian.com:443` pass the proxy
- **AND** the plugin runtime is installed in the project's executable guest cache without unrestricted networking

#### Scenario: Outdated protected account policy

- **WHEN** a launch with the updated wrapper selects a protected `rovodev-account` policy from an earlier release that omits `acli.atlassian.com:443`, such as the four-host revision `rovodev-2026-12-09-v3`
- **THEN** the wrapper reports a policy validation error before starting the application

#### Scenario: Unrepresentable dynamic destination

- **WHEN** the CLI requires a customer-specific or wildcard destination absent from the protected exact-host policy
- **THEN** the provider launch stops before application execution and reports that the destination requires an explicit supported policy decision
