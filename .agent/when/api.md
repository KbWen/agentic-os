# API Endpoints

**Open when** the change creates, modifies or deprecates an endpoint, and your project's `.agents/skills/api-design/SKILL.md` has no `## Checklist` with `/test` cases (ours has one that says the same).

## In `/implement`

- For EVERY endpoint created or modified, enforce during implementation:
  - Input validation at controller level BEFORE business logic
  - Consistent error response format (code/message/details)
  - Auth check present (or explicit `public` annotation)
  - Pagination for list endpoints
  - Parameterized queries — NEVER string concatenation
  - Correct HTTP status codes (201 for POST create, 204 for DELETE, etc.)

## In `/test`: Mandatory Cases

- [ ] Input validation rejects invalid data with structured error response
- [ ] List endpoints return paginated results
- [ ] Correct HTTP status codes per action (201/204/404/422)
- [ ] Error responses don't leak internals (no stack traces, no SQL, no file paths)
