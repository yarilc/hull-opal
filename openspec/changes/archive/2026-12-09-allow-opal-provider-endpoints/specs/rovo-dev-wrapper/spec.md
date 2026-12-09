# Spec Delta

## MODIFIED Requirements

### Requirement: Restricted provider networking

Provider sessions SHALL admit only verified Rovo Dev and account destinations recorded in the protected policy. The shipped `rovodev-account` profile SHALL admit exactly `as.atlassian.com:443`, `api.atlassian.com:443`, and `api.statsig.com:443`. A required destination that cannot be represented safely SHALL stop the launch with actionable guidance. The wrapper SHALL NOT fall back to unrestricted networking.

#### Scenario: Verified provider destination

- **WHEN** the selected policy contains an exact hostname and port observed or documented for the selected Rovo Dev account flow
- **THEN** provider networking permits that destination subject to the shared TLS and proxy controls

#### Scenario: Shipped profile allows the three HTTPS destinations

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to any of the three allowed destinations
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to other provider hostnames or ports under that profile

#### Scenario: Outdated protected account policy

- **WHEN** a launch with the updated wrapper selects a protected `rovodev-account` policy that lists only `as.atlassian.com:443`
- **THEN** the wrapper reports a policy validation error before starting the application

#### Scenario: Unrepresentable dynamic destination

- **WHEN** the CLI requires a customer-specific or wildcard destination absent from the protected exact-host policy
- **THEN** the provider launch stops before application execution and reports that the destination requires an explicit supported policy decision
