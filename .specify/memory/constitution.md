# AI Agent Project Starter Constitution

## Core Principles

### I. Spec Before Code

Every feature starts with an approved understanding of WHAT and WHY in
`specs/<feature>/spec.md`. UI features also require `design.md`. Do not
implement production behavior from chat alone.

### II. tasks.yaml Is the Work Board

Executable work lives only in `specs/<feature>/tasks.yaml`. Spec Kit
`tasks.md` and Superpowers plan checklists are drafts until converted.
Status, dependencies, contracts, and execution evidence must stay in YAML.

### III. Role Separation (NON-NEGOTIABLE)

Backend, Frontend, QA, and Integration agents own their task types.
Implementation agents move tasks to `review`, not `done`. Only independent
verification (QA/Integration, or an explicitly authorized reviewer) marks
`done`.

### IV. Test-First Implementation (NON-NEGOTIABLE)

For implementation tasks: write a failing test first, watch it fail, then
write minimal code to pass. Skipping TDD requires an explicit user exception
for that task.

### V. Contract Honesty

Do not change API contracts, acceptance criteria, or shared schemas silently.
Update `spec.md`, related tasks, and dependents in the same change set.
Frontend must not invent fields absent from the agreed contract.

### VI. Design Gate for UI

No production UI implementation without reading approved `design.md` (or the
referenced design source). Unapproved design keeps FE production tasks
`blocked`. Mocks may proceed only when the task explicitly allows them.

### VII. Parallelism With Clear Dependencies

BE and FE UI may proceed in parallel when the API contract is clear and FE
uses mocks. FE integration depends on both BE and FE UI. QA/INT depend on
the implementations they verify.

### VIII. Safety and Evidence

Never log passwords, tokens, secrets, or sensitive personal data. Every child
task records assignee, times, changed files, commands, test results, notes,
and blockers. Validate `tasks.yaml` before and after edits.

## Development Workflow

1. Brainstorm / clarify intent (Superpowers).
2. Maintain project principles via `/speckit-constitution` when they change.
3. Specify with `/speckit-specify` → `spec.md`.
4. Add `design.md` for UI features.
5. Plan with `/speckit-plan` → `plan.md`.
6. `/speckit-tasks` using project overrides, then
   `python scripts/bridge_tasks_to_yaml.py …` and `validate_tasks.py`.
7. Optional: `/speckit-analyze`, `/speckit-checklist`.
8. Execute one matching `ready` task with TDD; set `review` when complete.
9. QA/INT verify and mark `done`.

Do not use `/speckit-implement` as the default executor in this repository.

## Governance

- This constitution and `AGENTS.md` supersede informal skill defaults.
- Amendments require updating `AGENTS.md` and this file together when behavior
  changes.
- CI must keep validating `tasks.yaml` structure and completion evidence.

**Version**: 1.0.0 | **Ratified**: 2026-07-17 | **Last Amended**: 2026-07-17
