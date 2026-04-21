# Agent Development Guide

## Commands

- `pnpm dev` - Start all dev servers (web:3000, admin:3001)
- `pnpm build` - Build all packages and apps
- `pnpm check` - Run all checks (format, lint, types)
- `pnpm check:lint` - OxLint across all packages
- `pnpm check:types` - TypeScript type checking
- `pnpm fix` - Auto-fix format and lint issues
- `pnpm turbo run <command> --filter=<package>` - Target specific package/app
- `pnpm --filter=@plane/ui storybook` - Start Storybook on port 6006

## Code Style

- **Imports**: Use `workspace:*` for internal packages, `catalog:` for external deps
- **TypeScript**: Strict mode enabled, all files must be typed
- **Formatting**: oxfmt, run `pnpm fix:format`
- **Linting**: OxLint with shared `.oxlintrc.json` config
- **Naming**: camelCase for variables/functions, PascalCase for components/types
- **Error Handling**: Use try-catch with proper error types, log errors appropriately
- **State Management**: MobX stores in `packages/shared-state`, reactive patterns
- **Testing**: All features require unit tests, use existing test framework per package
- **Components**: Build in `@plane/ui` with Storybook for isolated development


<claude-mem-context>
# Memory Context

# [aiv-plane] recent context, 2026-04-21 9:28am GMT+7

Legend: 🎯session 🔴bugfix 🟣feature 🔄refactor ✅change 🔵discovery ⚖️decision
Format: ID TIME TYPE TITLE
Fetch details: get_observations([IDs]) | Search: mem-search skill

Stats: 17 obs (7,200t read) | 116,072t work | 94% savings

### Apr 21, 2026
333 7:09a 🔵 aiv-plane Docker File Structure Confirmed
335 7:10a 🔵 aiv-plane Docker Compose Services and Environment Configuration Confirmed
336 7:12a 🔵 aiv-plane .env Files Missing — Setup Required Before Docker Build
337 7:19a 🔵 aiv-plane Docker Build: Environment Variable Requirements per App
338 " 🔵 aiv-plane apps/live: Full Docker Build Architecture and Required Env Vars
340 7:20a 🔵 aiv-plane docker-compose.yml: Full Service Architecture Confirmed
342 7:21a ✅ docker-compose.yml and .env Fixed: live Service Now Has Required Runtime Env Vars
345 9:17a 🔵 Caddy Docker Proxy: Global Config Block Must Be First in Caddyfile
347 " 🔵 aiv-plane Caddyfile.ce: Global Options Block Appears After Named Snippet — Root Cause of Proxy Error
349 " 🔴 Caddyfile.ce and Caddyfile.aio.ce: Global Options Block Moved to First Position
352 9:18a 🔴 Caddyfile Fix Verified: Global Options Block Now First in Both CE Variants
353 9:20a 🔵 aiv-plane AIO Deployment Uses dist/Caddyfile, Not apps/proxy/Caddyfile.aio.ce Directly
355 " 🔵 aiv-plane AIO dist/Caddyfile Is a Build Artifact Copied from Caddyfile.aio.ce at Build Time
358 9:21a 🔵 aiv-plane-proxy Docker Image Still Contains Old Broken Caddyfile — Rebuild Required
361 9:22a 🔵 aiv-plane-proxy Rebuild With Patched Caddyfile Still Crashes — Fix Did Not Take Effect
363 9:24a 🔵 Source Files Confirmed Correctly Patched — Volume Mount or Runtime Override Causing Persistent Caddy Failure
365 9:27a 🔴 aiv-plane Caddy Proxy Fixed: SITE_ADDRESS Default Value Added to Prevent Empty Keyless Site Block

Access 116k tokens of past work via get_observations([IDs]) or mem-search skill.
</claude-mem-context>