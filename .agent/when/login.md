# Login, Passwords, Tokens, Sessions, Roles

**Open when** the change touches login, password, token, session, role or permission, and your project's `.agents/skills/auth-security/SKILL.md` has no `## Checklist` with `/test` cases (ours has one that says the same).

## In `/plan`

- Include auth/permission risk checks and security verification in the plan.

## In `/implement`

- Passwords MUST use bcrypt (cost 12+) or argon2id — NEVER plaintext
- Access tokens: short-lived, in memory only (NOT localStorage)
- Refresh tokens: httpOnly, secure, sameSite cookie
- Rate limiting on auth endpoints (5 failures → progressive delay lockout)
- Generic error messages ("Invalid email or password") — never reveal which field is wrong

## In `/test`: Mandatory Cases

- [ ] Unauthenticated request → 401
- [ ] Wrong role/permission → 403
- [ ] Expired token → 401
- [ ] Manipulated token (wrong signature) → 401
- [ ] Rate limit triggers after N failures
- [ ] Password stored as hash (NOT plaintext) — verify in DB/mock
