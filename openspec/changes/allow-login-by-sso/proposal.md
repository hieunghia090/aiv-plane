## Why

Teams that centralize identity through Microsoft 365 need a clear, administrator-controlled way to offer SSO login without exposing configuration to regular users. Adding Microsoft 365 SSO as the first God Mode-managed SSO method makes enterprise login easier to configure and easier for users to find.

## What Changes

- Add Microsoft 365 SSO as an available authentication method configurable only from God Mode.
- Add God Mode configuration for Microsoft 365 tenant ID, client ID, client secret, scopes, enablement, and optional user sync settings.
- Add a "Continue with Microsoft 365" login option to the authentication screens.
- Order the Microsoft 365 SSO login option directly above the OIDC login option when both are enabled.
- Preserve existing email, magic code, Google, GitHub, GitLab, Gitea, and OIDC behavior.

## Capabilities

### New Capabilities

- `sso-login`: User login through a God Mode-configured Microsoft 365 SSO provider, including admin configuration, login screen placement, and authentication flow requirements.

### Modified Capabilities

- None.

## Impact

- Backend Microsoft 365 SSO provider routing and callback handling.
- Instance configuration keys and God Mode configuration APIs.
- God Mode authentication settings UI.
- Web and Space login option ordering.
- Shared instance and authentication TypeScript types.
- Authentication error code mapping and user-facing messages.
- Backend and frontend tests for SSO configuration, visibility, and login flow behavior.
