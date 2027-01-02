# Domain Documents

**Open when** `docs/architecture/` exists, or the spec or the log's `Primary Domain Snapshot` names a `primary_domain` other than `none` (`feature` / `architecture-change`); `docs/reviews/` holds `routing_actions` with `status: pending`; or a `quick-win` / `hotfix` changed how a module works in a non-obvious way.

## In `/bootstrap`

- Take `primary_domain` from task frontmatter or paths. Record `Primary Domain Snapshot: <domain>` (relevant spec's `primary_domain`, else `none`) in the header before leaving bootstrap.
- READ `docs/architecture/<primary_domain>.md` (L1) ONLY if its frontmatter declares BOTH `status: living` and `domain:` (outside the context budget); else not L1, name it in an advisory.
- No L1 -> one report line (`/govern-docs`).
- **Partial adoption advisory**: a spec declares `primary_domain` but `docs/architecture/` or `docs/README.md` lacks an adoption surface -> name it; no broad scan.

## In `/ship`: Knowledge Consolidation

**Capability-by-presence with snapshot accountability**: Read `Primary Domain Snapshot` from the active Work Log first. If the current spec lacks `primary_domain` but the snapshot records a non-`none` value, treat the snapshot as authoritative for ship gating and require an explicit justification for why the field was removed. If both the spec and snapshot are missing/`none`, skip this step entirely.

**Forward-only** (AC-33): specs that shipped earlier and are no part of this task are not consolidated after the fact.

**Domain Doc Gate** (AC-15): If the current spec or the `Primary Domain Snapshot` indicates `primary_domain` and Domain Doc L2 (`docs/architecture/<primary_domain>.log.md`) was NOT modified in this branch, MUST prompt:
`"Domain doc not updated. Spec or bootstrap snapshot still points to primary_domain '<domain>'. Summarize or justify skip against that recorded field."` Missing justification = ship gate fail. It says why this domain needs no entry, and why the field left the spec if it did. Acceptable examples: `"L1 already covers this incremental change; no new domain decision was introduced."`. Generic skip text is invalid.

**Advisory Lock Check** (AC-17): Before writing L2, check `.agentcortex/context/domain/<domain>.lock.json`. If a non-stale lock exists for another session, warn: `"⚠️ Domain doc lock held by [owner] since [updated_at]. Concurrent write risk. Proceed? (yes/no)"`. This is advisory — it warns but does not hard-block.

**Consolidation Steps**:
a. Read `## Domain Decisions` from the referenced spec. If absent, skip (no entries to consolidate).
b. Build the entry block:
   ```markdown
   ### [<primary_domain>][<YYYY-MM-DD>][<branch-name>]
   source_spec: docs/specs/<feature>.md
   source_sha: <HEAD SHA>

   <copy each [DECISION] / [TRADEOFF] / [CONSTRAINT] entry verbatim>
   ```
c. **Diff Preview** (AC-16, feature / architecture-change): Show the entry block as a diff preview before writing. No wait when every entry is word for word from the spec the user approved; otherwise require user confirmation.
d. Append the entry block to `docs/architecture/<primary_domain>.log.md` (L2, append-only — NEVER modify or delete existing entries).
e. For each `secondary_domain` in the spec's `secondary_domains` list: append a cross-reference pointer only to that domain's L2 — no content duplication:
   ```markdown
   ### [<secondary_domain>][<YYYY-MM-DD>][<branch-name>]
   cross-ref: See [<primary_domain>][<YYYY-MM-DD>][<branch-name>] in docs/architecture/<primary_domain>.log.md
   ```
f. **Restructure Advisory** (AC-19): Count L2 entries in the `primary_domain` log. If any section has ≥ `domain_doc.restructure_threshold` entries (default: 5 from `.agent/config.yaml`), output advisory: `"Domain doc '<domain>' has N entries. Consider /govern-docs --restructure <domain>."`

**Pending routing actions**: a review snapshot in `docs/reviews/` whose `routing_actions` have `status: pending` for files of this `primary_domain` -> resolve them before ship, or record the deferral and its reason in the log.

## After a Small Change

A `quick-win` or `hotfix` that changed how a module works in a non-obvious way -> one line after the ship, *"Worth one line in `docs/architecture/<domain>.log.md`: <the decision or constraint>?"* (domain from the task or the changed paths; unclear: name none). If the user agrees, append a minimal L2 entry (date, branch, 1-line decision/constraint), creating the file if missing.
