---
name: database-design
description: Design schemas and migrations when persistent data structures change.
---

<!-- This is a SCAFFOLD skill -->

# Database Design

## Project rules

None yet. `/app-init` or you add them here, one line each; from then on they are binding and win over `## Conventions`. Until then the existing code wins over `## Conventions`.

## When to Apply

Tables, schema, migrations or data access patterns are created or changed, in every class: `/plan`, `/implement`, `/review`, `/test`.

## Conventions

> Defaults for what `## Project rules` and the existing code leave open. Neither lifts `security_guardrails.md` or a security item in `## Checklist`: on a clash keep the security item and say so.

### Tables
- Every table has `id` (primary key), `created_at`, `updated_at`.
- UUID or auto-increment IDs: one of them everywhere (per ADR).
- Soft delete (`deleted_at`) if the ADR says so.
- Names: snake_case; tables plural (`order_items`), columns like `first_name`, `is_active`, `user_id`; a many-to-many table like `user_roles (user_id, role_id)`.
- More than 30 columns: split by domain.

### Indexes
- Every foreign key column has an index; most databases do not add one.
- An index for columns often used in WHERE; in a composite one the most selective column first. No more than that: each slows writes.
- A unique constraint for what must be unique in the business (email, username).

### Migrations
- **One migration per logical change**, as a file, never by hand against the DB and not by ORM auto-sync alone.
- **Reversible by default**: every `up` has a `down`, unless the project ADR picks forward-only (`engineering_guardrails.md` §12.3).
- **Never modify a shipped migration**: write a new one.
- **Schema first, data second**: a backfill is a migration of its own.

### Integrity
- The database enforces it, not the application alone: foreign keys, NOT NULL on required fields, CHECK for enum-like fields and ranges, sensible defaults.

### Queries
- Parameterized queries or ORM bindings, NEVER string concatenation.
- Name the columns, no `SELECT *`. `LIMIT` on every list query, also a paginated one.
- A transaction around writes to several tables. Bulk inserts in batches.

## Checklist

`/plan`:
- [ ] In the spec: new tables, changed columns
- [ ] Planned: indexes for the queries, the way back, a backfill when the table already holds data

`/implement` and `/review`:
- [ ] No SQL built from strings
- [ ] Sensitive columns are named, for encryption or hashing by the security guardrails; no secret in a connection string in the code
- [ ] No schema change without a migration file
- [ ] **Test rollback** (reversible strategy): up → verify → down → verify → up (if reversible)
- [ ] The old code still works until both are deployed
- [ ] Foreign keys, their indexes, NOT NULL and defaults are set
- [ ] Transactions are all-or-nothing for related writes
- [ ] No N+1 queries
