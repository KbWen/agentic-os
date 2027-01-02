# UI Work

**Open when** the change touches what users see in production code: screens, components, layouts, styling, animations, navigation; or `frontend-patterns` is active. Not for `tiny-fix`, backend, CLI, infrastructure or non-visual config.

## The Design

> All UI changes follow **Design → Export → 1:1 Translate → Verify**.

**Scope Exemption (Directory-Based)**: This rule applies **only** to production code directories (`src/`, `app/`, `lib/`, `packages/`, or where this project keeps its product code, like `pages/`, `cmd/`). Files in `tools/`, `scripts/`, `scratch/`, `tests/`, `__tests__/`, `*.test.*`, `*.spec.*`, and `.agentcortex/` are **automatically exempt**.

**Design Source of Truth (DSoT)**: The canonical visual specification for UI work. Default tool: **Stitch**. Alternative tools (Figma, Pencil, etc.) are equally valid — and with no design tool, a committed Markdown/ASCII wireframe file (e.g. `docs/design/<screen>.md`, describing layout + component structure + states) is an equally valid artifact. The requirement is a linkable, inspectable artifact (a URL **or a file path**), not a specific tool.

1. **Design**: Create or update the visual specification in the DSoT tool. MUST produce a linkable artifact (URL or file path).
2. **Export**: Extract implementation-ready specs (tokens, spacing, typography, component structure) from the DSoT.
3. **1:1 Translate**: Implementation MUST faithfully reproduce the DSoT spec. Intentional deviations require explicit approval recorded in the Work Log with rationale.

## In `/plan`: Design Gate

1. **Design Artifact Required**: The plan MUST include a `Design:` entry — a DSoT link (Stitch/Figma/Pencil) **or** a committed wireframe file (`docs/design/<screen>.md`).
2. **No Artifact = Plan Incomplete**: No design artifact → verdict **fail** (`missing: [design_link]`). Agent MUST stop: "⚠️ UI changes but no design link — provide a DSoT URL or a committed wireframe file (`docs/design/<screen>.md`) first."
3. **Design Scope Coverage**: Every UI-affecting step in the plan MUST reference which screen/component in the DSoT it implements. Orphan UI steps (no DSoT mapping) = plan quality gate fail.

When the design link is present, record in the Work Log under `## Design Reference`:
```markdown
## Design Reference
- Tool: stitch|figma|pencil|other
- Link: <URL or file path>
- Approved: yes|pending
- Coverage: [list of screens/components mapped to plan steps]
```

## In `/implement`: Design Approval Check

Before writing ANY UI rendering code, AI MUST verify:

1. **Design Exists**: A `## Design Reference` block with a valid `Link:` is present in the Work Log (set during `/plan`). Missing = **STOP**. Route back to `/plan` to add the design.
2. **Design Approved**: If `Approved: pending`, agent MUST ask: "⚠️ Design is still pending approval. Confirm the design in [DSoT tool] is finalized before implementing UI. Proceed? (yes/wait)"
3. **Export Ready**: Implementation-ready specs (spacing, colors, typography, component structure) are extractable from the DSoT. If the design is a rough sketch without exportable detail, flag: "⚠️ Design lacks implementation-ready detail. Request a refined export before proceeding."

**On violation**: UI rendering code without a verified design link = **Gate FAIL**. Revert to `/plan`.

**Exempt**: Non-UI code within a UI task (API integration, state management, data layer) may proceed while design approval is pending — only UI rendering code (layouts, components, styling) is blocked.

For every data-dependent component and form:
- For EVERY data-dependent component, implement ALL four states: loading, error, empty, success
- No business logic in components — extract to hooks/services
- No prop drilling deeper than 2 levels
- Disable form submit button during submission

## In `/review`: Design Compliance Check

1. **Design Link Verification**: Confirm `## Design Reference` exists in the Work Log with a valid `Link:`. Missing link on a UI task → **Review verdict = Not Ready**.
2. **1:1 Fidelity Audit** — compare implementation against DSoT (Stitch, Figma, Pencil, etc.):
   - Layout structure (component hierarchy, positioning, flow)
   - Spacing & sizing (margins, padding, dimensions)
   - Typography (font family, size, weight, line-height)
   - Colors & theming (exact values, dark/light variants if specified)
   - Interactive states (hover, focus, disabled, loading, error, empty)
   - Responsive behavior (if specified in the design)
3. **Deviation Severity**:
   - **HIGH**: Structural deviation (wrong component, missing element, incorrect layout flow) → Review verdict = **Not Ready**. MUST fix.
   - **MEDIUM**: Metric deviation (spacing off by >2px, wrong font weight, color mismatch) → Must fix or obtain explicit design-owner approval recorded in Work Log.
   - **LOW**: Minor polish (sub-pixel rounding, platform-specific rendering) → Informational.

Append to the review output:

```
## Design Compliance
| Element | DSoT Reference | Implementation | Verdict |
|---------|---------------|----------------|---------|
| [component/screen] | [DSoT link § section] | [file:line] | ✅ Match / ⚠️ Deviation / ✗ Missing |
```

Any `✗ Missing` or unresolved HIGH `⚠️ Deviation` → cannot proceed to `/test`.

## In `/test`: Mandatory Cases

- [ ] Data-dependent components render all 4 states (loading, error, empty, success)
- [ ] Forms that submit: submission disabled during request (no double-submit)
