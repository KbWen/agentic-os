# A Spec, Document or Raw Material Is Given

**Open when** the user gives a spec, a document or requirements with the task, before `/bootstrap` has classified it.

- Frozen spec (`status: frozen`, `source: external`) -> Bootstrap Lite: read it, generate no spec, take the tier from its Feature Inventory.
- Else run `/spec-intake` BEFORE continuing.
- **External authority rule**: Treat substantial external architecture or product material as `/spec-intake` input even when the user frames it as "background context" (design docs, PRDs, acceptance criteria, rollout plans, "continue from this spec", any multi-paragraph requirements). It never overrides a Domain Doc L1.
