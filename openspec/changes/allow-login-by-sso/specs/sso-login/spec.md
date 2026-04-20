## ADDED Requirements

### Requirement: God Mode Microsoft 365 SSO configuration

The system SHALL allow only God Mode instance administrators to configure Microsoft 365 SSO authentication for the instance.

#### Scenario: Instance admin configures Microsoft 365 SSO

- **WHEN** an instance administrator opens God Mode authentication settings
- **THEN** the system SHALL provide Microsoft 365 SSO configuration fields for tenant ID, client ID, client secret, scopes, display name, enablement, and sync enablement

#### Scenario: Non-admin cannot configure Microsoft 365 SSO

- **WHEN** a non-admin user attempts to access or update Microsoft 365 SSO configuration
- **THEN** the system SHALL deny access and SHALL NOT expose Microsoft 365 SSO secrets

### Requirement: Microsoft 365 SSO login visibility

The system SHALL show the Microsoft 365 SSO login option only when Microsoft 365 SSO is enabled and fully configured.

#### Scenario: Microsoft 365 SSO is enabled and configured

- **WHEN** Microsoft 365 SSO has required provider settings and `IS_MS365_SSO_ENABLED` is active
- **THEN** Web and Space login screens SHALL show a Microsoft 365 SSO login option

#### Scenario: Microsoft 365 SSO is disabled or incomplete

- **WHEN** Microsoft 365 SSO is disabled or missing required provider settings
- **THEN** Web and Space login screens SHALL hide the Microsoft 365 SSO login option

### Requirement: Microsoft 365 SSO login ordering

The system SHALL render the Microsoft 365 SSO login option directly above the OIDC login option when both options are available.

#### Scenario: Microsoft 365 SSO and OIDC are both available

- **WHEN** the login screen renders enabled OAuth-style authentication options
- **THEN** the Microsoft 365 SSO login option SHALL appear immediately before the OIDC login option

#### Scenario: OIDC is unavailable

- **WHEN** Microsoft 365 SSO is available and OIDC is unavailable
- **THEN** the Microsoft 365 SSO login option SHALL remain visible in the authentication options list

### Requirement: Microsoft 365 SSO authentication flow

The system SHALL authenticate users through the configured Microsoft 365 SSO provider using a secure authorization callback flow.

#### Scenario: Successful Microsoft 365 SSO login

- **WHEN** a user completes the configured Microsoft 365 SSO provider flow successfully
- **THEN** the system SHALL create or update the linked Microsoft 365 SSO account, authenticate the user, and redirect to a safe target path

#### Scenario: Invalid Microsoft 365 SSO callback

- **WHEN** the Microsoft 365 SSO callback is missing a code, has invalid state, or fails provider validation
- **THEN** the system SHALL reject the callback and redirect with a Microsoft 365 SSO-specific authentication error

### Requirement: Microsoft 365 SSO account linking

The system SHALL link Microsoft 365 SSO identities to Plane users using the `ms365` provider key and provider subject identifier.

#### Scenario: Existing Microsoft 365 SSO account logs in

- **WHEN** the Microsoft 365 provider returns a subject identifier already linked to a Plane user
- **THEN** the system SHALL authenticate the linked user and update stored token metadata

#### Scenario: New Microsoft 365 SSO identity logs in

- **WHEN** the Microsoft 365 provider returns a valid email and subject identifier not linked to an existing account
- **THEN** the system SHALL create or associate the Plane user according to existing signup rules

### Requirement: Optional Microsoft 365 SSO profile sync

The system SHALL sync user profile data from Microsoft 365 SSO only when Microsoft 365 SSO sync is enabled.

#### Scenario: Microsoft 365 SSO sync enabled

- **WHEN** a user logs in with Microsoft 365 SSO and `ENABLE_MS365_SSO_SYNC` is active
- **THEN** the system SHALL update supported profile fields from provider claims

#### Scenario: Microsoft 365 SSO sync disabled

- **WHEN** a user logs in with Microsoft 365 SSO and `ENABLE_MS365_SSO_SYNC` is inactive
- **THEN** the system SHALL preserve existing user-managed profile fields
