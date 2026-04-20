## 1. Backend Configuration

- [ ] 1.1 Add Microsoft 365 SSO instance configuration variables with encrypted storage for `MS365_CLIENT_SECRET`
- [ ] 1.2 Add `IS_MS365_SSO_ENABLED` initialization to the instance configuration command
- [ ] 1.3 Add `ms365` to account provider choices and create the database migration
- [ ] 1.4 Add Microsoft 365 SSO-specific backend authentication error codes
- [ ] 1.5 Expose derived Microsoft 365 SSO availability from the public instance info response without exposing secrets

## 2. Backend Authentication Flow

- [ ] 2.1 Implement the Microsoft 365 SSO authentication provider using the existing OAuth/OIDC-style adapter flow
- [ ] 2.2 Derive Microsoft identity platform v2.0 endpoints from the configured tenant ID
- [ ] 2.3 Validate provider responses, state, subject identifier, and email before completing login
- [ ] 2.4 Add app Microsoft 365 SSO initiate and callback endpoints under `/auth/ms365/`
- [ ] 2.5 Add Space Microsoft 365 SSO initiate and callback endpoints under `/auth/spaces/ms365/`
- [ ] 2.6 Wire Microsoft 365 SSO routes and view exports into the authentication URL module
- [ ] 2.7 Gate profile synchronization behind `ENABLE_MS365_SSO_SYNC`

## 3. God Mode UI

- [ ] 3.1 Extend shared instance authentication types with Microsoft 365 SSO keys and config fields
- [ ] 3.2 Add a Microsoft 365 SSO configuration summary component for the God Mode authentication list
- [ ] 3.3 Add the Microsoft 365 SSO configuration page and form for tenant ID, client ID, client secret, scopes, display name, enablement, and sync enablement
- [ ] 3.4 Register the God Mode Microsoft 365 SSO authentication route
- [ ] 3.5 Ensure regular users cannot access Microsoft 365 SSO configuration controls

## 4. Login UI

- [ ] 4.1 Add Microsoft 365 SSO to the Web login OAuth option builder
- [ ] 4.2 Add Microsoft 365 SSO to the Space login OAuth option builder
- [ ] 4.3 Order Microsoft 365 SSO directly above OIDC when both login options are enabled
- [ ] 4.4 Hide Microsoft 365 SSO login when disabled or missing required configuration
- [ ] 4.5 Add Microsoft 365 SSO-specific frontend error constants and user-facing messages

## 5. Verification

- [ ] 5.1 Add backend tests for Microsoft 365 SSO configuration, disabled state, callback validation, successful login, and profile sync behavior
- [ ] 5.2 Add frontend tests or focused coverage for God Mode Microsoft 365 SSO configuration visibility
- [ ] 5.3 Add frontend tests or focused coverage for Web and Space login option ordering
- [ ] 5.4 Run targeted backend authentication tests
- [ ] 5.5 Run `pnpm check:types`
- [ ] 5.6 Run `pnpm check:lint`
