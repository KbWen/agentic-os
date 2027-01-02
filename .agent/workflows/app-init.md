---
name: app-init
description: First-time APP project architecture initialization. Guides downstream projects to define their tech stack, conventions, and domain-specific skills.
tasks:
  - app-init
---

# /app-init

Once per project: the tech stack goes into an ADR, and the project's own rules into its skills. `/bootstrap` §0a names it when there is no project ADR.

- **`--partial`**, or one layer is added to or decided in a project that has its ADR: §8, not §1.
- **`--mode=onboard`**, or the user asks what state the repository is in, without a task: §10.
- "新增 skill", "add skill for X": §3 and §5 for that skill only.

It writes no project code. It overwrites no existing ADR, document or customized skill. It assumes no technology the user has not confirmed, even an obvious one. Aim for at most 3 turns: ask, generate, confirm.

## 1. Tech Stack Discovery

Ask in one message, never one question at a time:

```
🏗️ Let's set up your project architecture. Please answer briefly; I'll write the full ADR for your review.

1. **Project type**: Web app / Mobile app / Full-stack / API-only / Other?
2. **Frontend**: React / Vue / Next.js / Flutter / React Native / None / Other?
3. **Backend**: Node.js (Express/Fastify) / Python (FastAPI/Django) / Go / None / Other?
4. **Database**: PostgreSQL / MySQL / MongoDB / SQLite / Supabase / Firebase / Other?
5. **Auth strategy**: JWT / OAuth2 / Session-based / Third-party (Auth0/Clerk/Supabase Auth) / Other?

Optional: official doc URLs you want me to use (e.g. `https://nextjs.org/docs`). Without them I take the well-known ones.
```

- What the user already said in the conversation is not asked again.
- "Not sure yet": `[TBD]` in the ADR.
- Partial answers: fill in what you can, and ask only about critical items that are missing, at most 2 questions.

## 2. Generate Project ADR

Write `docs/adr/ADR-001-project-architecture.md` (number taken: the next free one) from `.agentcortex/templates/adr-tech-stack.md`, all sections from the answers, the `[TBD]` items listed under `## Open Decisions`.

Its head is its only entry, other sessions find it by that: `status: accepted`, `date` and `applies_to: ["**"]` (with the quotes). Leave out the template's lines `template`, `description` and `usage`.

The user already has ADRs of their own: leave them as they are and offer to integrate them.

## 3. Generate Domain Skills (Scaffolds)

One skill per part of the stack, `.agents/skills/<skill-name>/SKILL.md`: backend `api-design`, frontend `frontend-patterns`, database `database-design`, auth `auth-security`, and `doc-lookup` as soon as any technology is chosen. They are starting points and belong to the user.

- The file is not there: write it in the form of §5, with `## Conventions` for the chosen frameworks.
- It is there and has `<!-- This is a SCAFFOLD skill -->`: put the project's decisions into its `## Conventions`.
- **Project rules**: write every rule the user stated in Step 1 that a coder could not guess into `## Project rules` of its skill, one checkable line each, at most ten per skill, and replace the "None yet" paragraph with `This project chose these. They are binding and win over the conventions below.` Write nothing the user did not say; framework defaults stay in `## Conventions`. If a skill already holds project decisions inside `## Conventions` (older layout), leave them there and say so in the summary; no migration.
- **`doc-lookup`**: one that is there without the scaffold comment is the user's own; ask `"📚 Existing doc-lookup skill detected. Keep current / Overwrite with framework defaults / Merge?"`. Its `## Doc URL Registry` gets one row for each chosen technology and each other library the user named (ORM, UI, tests), and no others, in place of the "None yet" paragraph: the user's URL, else the official page of the technology.
- A new skill also gets its stub `.agent/skills/<skill-name>`, in the form of the stubs there: a head and three bullets.

## 4a. Generate Domain Docs (AC-7)

Write a file in `docs/architecture/` only when the answers say something about how that part works, and write that into it. A file with nothing but `[TBD]` would be read as the current design, so there is none: `system-overview.md` for the whole, `auth-flow.md` auth, `data-flow.md` database, `ui-patterns.md` frontend, `api-design.md` backend.

```markdown
---
status: living
domain: <domain-noun>
created: <YYYY-MM-DD>
last_updated: <YYYY-MM-DD>
---

# <Domain Name> — Layer 1 Synthesis

> This is the current effective design. Written by /app-init. Rewritten only by /govern-docs --restructure.
> Decision history is in docs/architecture/<domain>.log.md (L2 — append-only).

## Current Design

## Key Principles

## Constraints
```

Leave out a section that has no content. Write no `.log.md`. A file that exists is skipped, and the summary says so.

## 4b. Generate Docs Routing Skeleton (AC-2)

Copy `.agentcortex/templates/docs-readme.md` to `docs/README.md`. If it exists, do not overwrite it, and say: `"docs/README.md already exists — skipping file generation."` Give merge-safe retrofit guidance instead: which of its sections match the headings of the template. Replace it only when the user asks for that.

## 4c. Generate APP Feature Spec Template

Copy `.agentcortex/templates/spec-app-feature.md` to `.agentcortex/templates/spec-app-feature-<project>.md`, `<project>` from the repository name or the user. Keep the blocks the stack needs: endpoints (REST), queries and mutations (GraphQL), routes and components (frontend), schema migration (database). Set `primary_domain:` to the domain that fits most features.

## 5. Skill Scaffold Minimum Structure

Every generated SKILL.md has at least:

```markdown
---
name: <skill-id>
description: <What the skill does and the task context that should activate it.>
---

<!-- This is a SCAFFOLD skill -->
<!-- Generated by /app-init. Customize for your project. -->
<!-- Framework: [user's choice] | Generated: [date] -->

# <Skill Name>

## Project rules

None yet. `/app-init` or you add them here, one line each; from then on they are binding and win over `## Conventions`. Until then the existing code wins over `## Conventions`.

## When to Apply
[Classification triggers — which task types activate this skill]

## Conventions
> Defaults for what `## Project rules` and the existing code leave open. Neither lifts `security_guardrails.md` or a security item in `## Checklist`: on a clash keep the security item and say so.

[Project-specific conventions derived from ADR]

## Checklist
[What is easily missed with this tech stack, to check in /implement and /review]
```

`name` equals the name of the folder. `description` is not empty and says what the skill does and when to use it. The first `---` is the first bytes of the file; do not put HTML comments before it.

**Signal tier**: this form is machine-enforced only in the framework's own repository. In yours nothing checks it, and a tool silently skips a skill with a broken head: read the head back after writing.

## 6. Project Name

Set the line `- **Project Name**: <project>` in `current_state.md`, the same `<project>` as in §4c; `/spec-intake` finds the template by it. Edit the line directly: for `/app-init` this is allowed (`guard_context_write.py` cannot write a single section).

## 7. Output & Handoff

```
🏗️ App-Init Complete

## Generated Files
1. ADR: docs/adr/ADR-00N-project-architecture.md
2. Skills: [files]
3. Spec Template: .agentcortex/templates/spec-app-feature-<project>.md
4. Domain Docs: [created; skipped, already there]
5. docs/README.md: [created | skipped]

## Tech Stack
- Frontend: [choice] | Backend: [choice] | Database: [choice] | Auth: [choice]
- Official doc URLs configured for: [tech list]

## Open Decisions
- [TBD items]

## Next Step
Returning to /bootstrap with your original task.
```

Then go on with `/bootstrap` §1, with the new files.

## 8. Partial Mode

Open `.agent/when/new-layer.md` and follow it instead of §1 to §7.

## 9. Full Re-Run

"重新設定架構", "re-init app": read the ADR, ask what changed, and change it only as `.agent/workflows/adr.md` step 1 says: with the user's OK, in place, with a line under `## History`. Then bring skills and template in line with it (§3, §4c).

## 10. Onboard Mode

Read-only: it creates, changes and deletes no file. Open `.agent/when/onboard.md`.
