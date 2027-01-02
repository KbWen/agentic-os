# The State File Is Full

**Open when** `/ship` finds more than 10 entries in `## Ship History`, a WARN from `check_ssot_caps.py`, or a spec with `status: cancelled`.

- **Cancelled specs**: drop the index lines of specs with `status: cancelled`.
- **Spec Index Cap**: on the `check_ssot_caps.py` over-cap WARN, move the oldest `shipped` **index lines** into the single `## Spec Index Archive` section at the bottom of `current_state.md`, keeping cap-many inline (over-folding re-WARNs). Spec bodies stay in `docs/specs/` — moving one makes the entry a phantom and FAILs.
- If Ship History exceeds 10 entries, archive older entries to `.agentcortex/context/archive/ship-history-YYYY.md` and keep only the latest 10 in `current_state.md`.
- **Relative-link depth hazard**: content copied from `current_state.md` (depth 2) into `archive/` (depth 3) shifts `../` links one level shallow — broken links are CI-caught; M8 also WARNs. **Strip/convert them to plain text or absolute URLs before committing archived content.**
