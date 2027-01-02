# Tables and Migrations

**Open when** `database-design` is active: the change creates a table, modifies a schema or writes a migration. The project's own rules stand in `.agents/skills/database-design/SKILL.md`.

## In `/plan`

- Include migration safety, rollback shape, and schema verification in the plan.

## Migration Safety (every phase)

Schema changes to database tables require ALL of the following:
1. Read all existing migration files before writing a new one.
2. Determine migration strategy from project ADR or conventions (forward-only vs. reversible).
3. Record in the Work Log: **"Will this migration destroy existing user data? YES/NO + reasoning"**
4. Add an explicit test that verifies existing data survives the migration.

## In `/implement`

- For EVERY migration or schema change:
  - Migration file MUST exist (no manual SQL)
  - Every foreign key column MUST have an index
  - Migration SHOULD be reversible (up → verify → down → verify → up) — **unless** `engineering_guardrails.md` or project ADR specifies forward-only migrations. Guardrails take precedence.
  - One migration per logical change; don't mix DDL and DML

## In `/test`: Mandatory Cases

- [ ] Migration runs forward successfully
- [ ] Migration rolls back cleanly (skip if project uses forward-only migrations per guardrails)
- [ ] Foreign key constraints enforced (reject orphan records)
- [ ] NOT NULL constraints enforced
