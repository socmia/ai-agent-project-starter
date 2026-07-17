# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]

**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: Filled by `/speckit-plan`. In this repository, `plan.md` informs task breakdown; **`tasks.yaml` remains the executable board** (`AGENTS.md`).

## Summary

[Primary requirement + technical approach]

## Technical Context

**Language/Version**: [e.g., TypeScript 5.x / Java 21 / NEEDS CLARIFICATION]

**Primary Dependencies**: [e.g., NestJS, React / NEEDS CLARIFICATION]

**Storage**: [e.g., PostgreSQL / N/A]

**Testing**: [e.g., pytest, Vitest — TDD required for implementation tasks]

**Target Platform**: [e.g., Web + API]

**Project Type**: [e.g., web application]

**Performance Goals**: [domain-specific or N/A]

**Constraints**: [latency, security, compliance]

**Scale/Scope**: [users, screens, endpoints]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [ ] Spec exists and is approved enough to plan
- [ ] UI features have `design.md` (or FE production stays blocked)
- [ ] Work will be expressed as BE/FE/QA/INT tasks in `tasks.yaml`
- [ ] TDD planned for implementation tasks
- [ ] No silent API/contract changes

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── spec.md              # WHAT / WHY (/speckit-specify)
├── design.md            # UI design (required when feature has UI)
├── plan.md              # This file (/speckit-plan)
├── research.md          # Phase 0 (optional)
├── data-model.md        # Phase 1 (optional)
├── quickstart.md        # Phase 1 (optional)
├── contracts/           # Phase 1 (optional)
├── tasks.md             # Draft only (/speckit-tasks)
└── tasks.yaml           # Executable SSOT (bridge script)
```

### Source Code (repository root)

```text
# Replace with the real layout for this feature. Prefer existing repo structure.
backend/   # or api/, server/, …
frontend/  # or web/, apps/web/, …
tests/
```

**Structure Decision**: [Document chosen layout]

## API / UI boundaries

Document contracts the BE and FE teams share:

| Endpoint | Method | Consumer screen | Notes |
|---|---|---|---|
| /api/v1/... | POST | Login | … |

FE may implement UI with mocks in parallel once this table is clear.

## Phase 0 — Research

[Decisions, alternatives, NEEDS CLARIFICATION resolutions]

## Phase 1 — Design

[Data model, contracts, quickstart notes]

## Phase 2 — Task bridge

After this plan is stable:

1. Run `/speckit-tasks` (uses project override template → role-tagged `yaml-task` blocks).
2. Run `python scripts/bridge_tasks_to_yaml.py specs/[###-feature]/tasks.md`
3. Run `python scripts/validate_tasks.py specs/[###-feature]/tasks.yaml`
4. Execute from `tasks.yaml` only (not `/speckit-implement`).

## Complexity Tracking

> Fill ONLY if Constitution Check has justified violations

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| … | … | … |
