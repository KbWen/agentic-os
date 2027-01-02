# Libraries, Frameworks, External APIs

**Open when** the change uses a framework or library, an external API, a package manager change or an unfamiliar platform capability; or `doc-lookup` is active.

## In `/plan`: External References Gate

1. Run `/research` first or verify equivalent official references already exist in the active Work Log.
2. Record them in `## External References` using authoritative sources only.
3. If the section is empty or `none`, planning MUST flag the gap and stop before `/implement`.

## In `/implement`

Delegate to [doc-lookup](../../.agents/skills/doc-lookup/SKILL.md): Conventions, Doc URL Registry, Fetch Protocol (including Trust Boundary and Failure Handling), and Checklist. Reuse current guidance; for cold, partial, or stale guidance, load applicable sections via the shared phase-entry metadata/cache protocol.
- This workflow permits skipping lookup only for standard-library-only code, the same page fetched this session, local typed source covering the exact API, or non-code changes without framework APIs.
- Before any framework/library API use, verify against official docs: signature, parameter names, return type, and defaults. Record `Ref: [URL] — confirmed [API/pattern] usage` in the Work Log.

## In `/review`

- As in `/implement`, by the skill. Across the full diff, verify API signatures, parameter order, and return types against official docs. Apply the skill Checklist for config, deprecations/migration, pinned versions, and implement TODOs; an unavailable lookup or training-data fallback remains unverified and does not resolve caveats. Flag missing `Ref:` traces in the Work Log (required by this caller even if the skill permits a code comment).
- External dependency discipline: if dependency manifests changed or repo-external APIs/platform features were used, verify `## External References` cites official sources and that implementation matches them.
- **External References Check**: an empty / `none` `## External References` section is a review warning and MUST be surfaced explicitly.
