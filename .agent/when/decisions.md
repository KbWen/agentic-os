# Decisions in the Log

**Open when** `## Decisions` in the Work Log holds an entry and `/ship` runs. Every tier except `tiny-fix`.

## Decision Disposition

Append one marker per entry — `→ promoted: ADR-<id>` (project-wide impact, new precedent, or reversal → author that ADR, or change it with the user's OK, + its Index line this ship) / `→ consolidated: L2 <domain>` (the ship L2 entry) / `→ local`. `→ local` is illegal for an entry naming an `ADR-<n>` or reversing a durable decision — use promoted/consolidated. Populate `decisions[]` of the archive index record (`ship.md §State Update & Archival`, 3) with each entry's title. Headless: self-mark; `check_decision_disposition` WARNs on unmarked logs and ADR-naming locals.
