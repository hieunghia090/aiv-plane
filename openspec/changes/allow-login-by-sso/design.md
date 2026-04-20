## Context

Plane already supports multiple instance-level authentication methods that are configured from God Mode and surfaced as login options in Web and Space. Existing social providers follow the same backend pattern: an initiate endpoint redirects to a provider, a callback endpoint exchanges the authorization code, the provider maps identity data, and the shared adapter completes login or signup.

The first SSO provider will be Microsoft 365, backed by Microsoft Entra ID using the authorization code flow and OpenID Connect-compatible identity claims. Regular users should only see the resulting login option when God Mode has enabled and fully configured Microsoft 365 SSO.

## Goals / Non-Goals

**Goals:**

- Add Microsoft 365 SSO as the first God Mode-configured SSO authentication method.
- Keep SSO configuration and secrets available only to instance administrators.
- Add a Microsoft 365 login option to Web and Space login screens when enabled.
- Ensure the Microsoft 365 SSO option is ordered directly above OIDC when both options are available.
- Reuse the existing authentication adapter, account linking, safe redirect, and instance configuration patterns.

**Non-Goals:**

- Do not remove or change existing provider behavior.
- Do not expose SSO provider configuration in user-facing settings.
- Do not implement workspace-specific SSO policy in this change.
- Do not add multiple named SSO providers in this change; support Microsoft 365 first.
- Do not implement generic SAML SSO in this change.

## Decisions

### Model Microsoft 365 SSO as a first-class provider

Microsoft 365 SSO will use its own provider key, routes, configuration keys, error codes, and UI entries. The backend implementation can share OIDC-compatible protocol logic where appropriate, but user-facing login and God Mode configuration remain labeled as Microsoft 365 SSO.

Alternative considered: expose only the generic OIDC provider as SSO. This is simpler but does not satisfy the product requirement to add a distinct Microsoft 365 SSO login option above OIDC.

### Store Microsoft 365 SSO settings in instance configuration

Microsoft 365 SSO configuration will use `InstanceConfiguration` entries, matching existing God Mode-managed auth methods. Proposed keys:

- `IS_MS365_SSO_ENABLED`
- `MS365_TENANT_ID`
- `MS365_CLIENT_ID`
- `MS365_CLIENT_SECRET`
- `MS365_SCOPES`
- `MS365_DISPLAY_NAME`
- `ENABLE_MS365_SSO_SYNC`

Secrets remain encrypted. The public instance info endpoint exposes only derived availability such as `is_ms365_sso_enabled` and, if needed, a display label.

Alternative considered: environment-only configuration. That would be easier for deployments but would not support God Mode-only management.

### Derive Microsoft endpoints from tenant ID

God Mode will collect a Microsoft tenant ID rather than arbitrary endpoint URLs. The backend will derive the issuer and OAuth endpoints from the tenant ID and Microsoft identity platform v2.0 conventions. This gives administrators a focused MS 365 setup and keeps the first SSO implementation intentionally narrow.

Alternative considered: ask administrators for issuer, authorization, token, and userinfo URLs. That is more flexible, but it turns the first MS 365 SSO pass into generic OIDC configuration.

### Use the existing login flow shape

Microsoft 365 SSO will add app and space initiate/callback endpoints under `/auth/ms365/` and `/auth/spaces/ms365/`. These endpoints will perform instance setup checks, state validation, safe redirect handling, login session creation, and error redirects consistently with the current OAuth providers.

Alternative considered: handle SSO entirely on the frontend. That would expose too much configuration and duplicate security-sensitive callback logic.

### Keep login ordering deterministic

Web and Space OAuth option builders will include Microsoft 365 SSO before OIDC. If OIDC is unavailable in a given build, Microsoft 365 SSO should still render in the correct relative position among available providers.

Alternative considered: sort providers alphabetically. That would make the new placement requirement brittle.

## Risks / Trade-offs

- Microsoft 365 SSO and OIDC may share protocol details but have separate UI entries -> Keep provider keys and configuration keys explicit, and factor shared code only when it reduces duplication without blurring behavior.
- Microsoft tenant or app registration misconfiguration can break login -> Validate required fields before enabling SSO and return Microsoft 365 SSO-specific errors.
- Unsafe redirects can leak users to untrusted destinations -> Reuse existing safe redirect helpers for every callback path.
- User records can collide across providers -> Store accounts with provider key `ms365` and provider subject as the account identifier.
- Profile sync can overwrite user-managed data -> Gate profile updates behind `ENABLE_MS365_SSO_SYNC`.

## Migration Plan

1. Add Microsoft 365 SSO configuration variables and database migration for the new provider key.
2. Deploy backend support while Microsoft 365 SSO defaults to disabled.
3. Deploy God Mode UI so admins can configure and enable Microsoft 365 SSO.
4. Deploy Web and Space login option updates.
5. Rollback by disabling `IS_MS365_SSO_ENABLED`; existing sessions and other auth methods remain unaffected.

## Open Questions

- Should Microsoft 365 SSO require verified email claims, or should this be configurable?
- Should the login button use the configurable display name, or always display "Continue with Microsoft 365"?
- Should later SSO providers reuse this flow through shared OIDC utilities or get their own provider modules?
