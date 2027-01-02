---
name: api-design
description: Design or review REST/GraphQL APIs when endpoints or contracts change.
---

<!-- This is a SCAFFOLD skill -->

# API Design

## Project rules

None yet. `/app-init` or you add them here, one line each; from then on they are binding and win over `## Conventions`. Until then the existing code wins over `## Conventions`.

## When to Apply

An endpoint is created, changed or deprecated, in every class: `/implement`, `/review`, `/test`.

## Conventions

> Defaults for what `## Project rules` and the existing code leave open. Neither lifts `security_guardrails.md` or a security item in `## Checklist`: on a clash keep the security item and say so.

- **Names**: plural resources (`/users`), kebab-case (`/order-items`), nested for what belongs to something (`/users/:id/orders`).
- **Success**: 200; POST that creates 201; DELETE 204.
- **List**: 20 per page.

```json
{ "data": [...], "pagination": { "total": 100, "page": 1, "per_page": 20, "has_next": true } }
```

- **Error**, the same form everywhere:

```json
{ "error": { "code": "VALIDATION_ERROR", "message": "Email is required",
             "details": { "field": "email", "constraint": "required" } } }
```

| Status | When | Code |
|---|---|---|
| 400 | Invalid input | VALIDATION_ERROR, INVALID_FORMAT |
| 401 | Not authenticated | UNAUTHORIZED |
| 403 | Not permitted | FORBIDDEN |
| 404 | Resource not found | NOT_FOUND |
| 409 | Conflict (duplicate) | CONFLICT, DUPLICATE |
| 422 | Business rule violation | UNPROCESSABLE |
| 429 | Rate limited | RATE_LIMITED |
| 500 | Server error | INTERNAL_ERROR |

- **Version** in the path (`/api/v1/users`). A breaking change needs a new one; the old one gets a `Sunset` header with the date and stays for N months.
- **Input**: check it at the controller or route, BEFORE business logic. Return ALL validation errors at once, not one at a time. Trim strings, escape HTML where applicable.

## Checklist

`/implement` and `/review`:
- [ ] Input validation on every endpoint; a maximum length on every string field
- [ ] Auth check on every endpoint, or an explicit `public` annotation
- [ ] No sensitive data in URL parameters: body or headers
- [ ] Errors do not leak internals (stack traces, SQL, paths)
- [ ] Rate limit considered, at least documented in the spec
- [ ] CORS as the ADR says
- [ ] Every list has pages and a default limit, and no N+1 query
- [ ] PUT and DELETE are idempotent
- [ ] One error form and a fitting status: a caught exception never becomes 200 with `{ success: false }`
- [ ] API fields are mapped, not the names of the DB columns
- [ ] Request and response examples in the spec match the code

`/test`:
- [ ] Invalid input is refused in the one error form, and nothing is saved
- [ ] Lists come in pages; each action has its status code (201, 204, 404, 422)
- [ ] No stack trace, SQL or file path in an error
