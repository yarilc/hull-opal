# Spec Delta

## MODIFIED Requirements

### Requirement: Private Rovo Dev state

The wrapper SHALL persist `.rovodev`, `.config/acli`, and `.local/share/acli` in private caller-owned state by default. In shared-state mode, all three paths below `/hull-home` SHALL be traversable and writable by the non-root caller, with `.local/share/acli` permitting native plugin execution. It SHALL support `HULL_OPAL_STATE_DIR` and `HULL_OPAL_CONFIG_DIR`, without copying credentials into the image.

#### Scenario: Shared native state

- **WHEN** no isolated state or configuration override is selected
- **THEN** the wrapper mounts the validated host `.rovodev`, `.config/acli`, and `.local/share/acli` directories at `/hull-home/.rovodev`, `/hull-home/.config/acli`, and `/hull-home/.local/share/acli` inside the session
- **AND** the non-root caller can traverse intermediate parent directories and read and write inside all three paths, and execute downloaded plugin binaries from `/hull-home/.local/share/acli`

#### Scenario: Isolated state

- **WHEN** the operator selects a valid `HULL_OPAL_STATE_DIR`
- **THEN** Rovo Dev state remains inside that private isolated home and the wrapper rejects a conflicting configuration override

#### Scenario: Unsafe state

- **WHEN** selected state is not private, is not caller-owned, or escapes its permitted root
- **THEN** the wrapper stops before starting the application and does not repair permissions automatically
