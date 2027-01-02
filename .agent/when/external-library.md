# Libraries, Frameworks, External APIs

**Open when** the change adds or updates a library or package, calls an external API or uses a platform capability you do not know; or the version of a framework matters, you are not sure of one of its APIs, or it gives an error; or `doc-lookup` is active. A call you know well, in the pinned version, needs no lookup.

## In `/plan`: External References Gate

For a new or external library, an external API, a package manager change or an unfamiliar platform capability:

1. Look up the official source, or run `/research`, unless the Work Log has it already.
2. Record it in `## External References`: authoritative sources only.
3. No official source there: planning MUST flag the gap and stop before `/implement`.

## In `/implement`

[doc-lookup](../../.agents/skills/doc-lookup/SKILL.md) says when to look (§When to Apply) and how: Doc URL Registry, Fetch Protocol with Trust Boundary and Failure Handling, Checklist.

- Check what you look up against official docs of the pinned version: signature, parameter names, return type, defaults. Record `Ref: [URL] — confirmed [API/pattern] usage` in the Work Log.
- No lookup for standard-library-only code, the same page fetched this session, local typed source covering the exact API, or non-code changes without framework APIs.

## In `/review`

- Across the full diff, by the same rule (§When to Apply of the skill): verify API signatures, parameter order and return types against official docs, then the skill's Checklist: config, deprecations/migration, pinned versions, open TODOs. Flag missing `Ref:` traces in the Work Log where a lookup was needed.
- A lookup that was not possible, or an answer from training data, remains unverified and does not resolve caveats.
- Dependency manifests changed, or external APIs or platform features used: `## External References` cites official sources and the code matches them. None there: a review warning, which MUST be surfaced explicitly.
