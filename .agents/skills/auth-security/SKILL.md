---
name: auth-security
description: Secure authentication and authorization when credentials, sessions, roles, or permissions change.
---

<!-- This is a SCAFFOLD skill -->

# Auth & Security

## Project rules

None yet. `/app-init` or you add them here, one line each; from then on they are binding and win over `## Conventions`. Until then the existing code wins over `## Conventions`.

## When to Apply

Login, registration, password, token, session, role, permission, access control or user data is touched, in every class: `/plan`, `/implement`, `/review` (MANDATORY), `/test`.

## Relationship to Security Guardrails

**Precedence**: security_guardrails.md > this skill, its `## Project rules` included. That file has the OWASP scan and the secret detection, this one the login itself.

## Conventions

> Defaults for what `## Project rules` and the existing code leave open. Neither lifts `security_guardrails.md` or a security item in `## Checklist`: on a clash keep the security item and say so.

### Tokens
- `POST /auth/login` with email and password gives an access token and a refresh token; requests carry `Authorization: Bearer <access>`; `POST /auth/refresh` gives a new pair.
- **Access token**: 15-30 min. In memory only, NOT localStorage (XSS).
- **Refresh token**: 7-30 days, in an httpOnly, secure, sameSite cookie. Each refresh issues a new one and invalidates the old one.
- **Revocation**: a blocklist for compromised tokens, or short expiry + DB check.

### Passwords
- bcrypt (cost 12+) or argon2id, NOT MD5 or SHA1. NEVER plaintext, not in logs, not even for a moment.
- At least 8 characters; a maximum, if any, not below 128.
- On registration, check against a breach database (HaveIBeenPwned API) if feasible.
- 5 failed logins → temporary lockout with progressive delay.

### Roles (RBAC)
- Tables `roles` (admin, editor, viewer), `permissions` (`users:read`, `posts:delete`), `user_roles`; roles have permissions, users have roles.
- Order on every request: `authenticate(req)` → `authorize('posts:write')` → handler.

### Sessions
- Auth cookies: `httpOnly`, `secure`, `sameSite=strict`.
- New session ID after login (session fixation).
- A password change ends all sessions. "Logout everywhere" exists for compromised accounts.

### Input
- Email: lowercase, trim, check the format.
- Compare tokens and passwords timing-safe.

## Checklist

`/plan`:
- [ ] In the spec: the auth flow (endpoints, tokens, storage), who can do what, and the session strategy (per ADR)

`/implement` and `/review`:
- [ ] Password hashing, refresh token rotation, token storage and cookies as above
- [ ] Tokens validated on EVERY protected endpoint, on every path to it
- [ ] Roles checked on the server; the frontend only hides. Admin endpoints check the role, not just the login
- [ ] Rate limit, or CAPTCHA, on login and registration; a rate limit on all auth endpoints
- [ ] Messages do not say whether a user exists: "Invalid email or password" at login, "If this email exists..." at registration and reset
- [ ] CSRF token on state-changing requests when a cookie authenticates them
- [ ] Nothing sensitive in the JWT payload: no password, no PII beyond the user ID
- [ ] No password in a log, also not through a logged request body
- [ ] Reset token: single use, limited in time
- [ ] CORS restricts origins
- [ ] No credentials or API keys in the code; no shared admin token: per-user auth with an audit trail

`/test`:
- [ ] Unauthenticated request → 401
- [ ] Wrong role → 403
- [ ] Expired token → 401
- [ ] Manipulated token (wrong signature) → 401
- [ ] Rate limit triggers after N failures
- [ ] Password change invalidates old tokens
- [ ] Password stored as a hash: look at what is saved
