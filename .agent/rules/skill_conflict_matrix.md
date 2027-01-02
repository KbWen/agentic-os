# Skill Conflict Matrix

Only conflicts observed in practice or architecturally obvious; a pair that is not here is assumed compatible until `/retro` records a better rule. `/bootstrap` reads it once and MUST record the chosen precedence or partitioning in `## Conflict Resolution`; later phases use that record.

| Skill A | Skill B | Relation | Guidance |
| --- | --- | --- | --- |
| dispatching-parallel-agents | test-driven-development | partial-conflict | Prefer TDD on the critical path; parallel dispatch is limited to isolated subproblems or verification tasks. |
| dispatching-parallel-agents | systematic-debugging | partial-conflict | Parallel work can collect observations, but the hypothesis -> verify loop stays sequential in one owner session. |
