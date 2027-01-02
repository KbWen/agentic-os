# Decisions in the Log

**Open when** `## Decisions` in the Work Log holds an entry and `/ship` runs. Every tier except `tiny-fix`.

## Decision Disposition

Append one marker per entry — `→ promoted: ADR-<id>` (project-wide impact, new precedent, or reversal → author that ADR, or change it with the user's OK, in this ship) / `→ consolidated: L2 <domain>` (the ship L2 entry) / `→ local`. `→ local` is illegal for an entry naming an `ADR-<n>` or reversing a durable decision — use promoted/consolidated. Pass each title to `work_record.py ship --decision`. Headless: self-mark; `work_record.py ship` refuses an unmarked entry, and `check_decision_disposition` WARNs on ADR-naming locals.
