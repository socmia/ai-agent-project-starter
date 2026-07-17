---
description: "Task draft template for Spec Kit → tasks.yaml bridge"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `design.md` (required when feature has UI), `research.md`, `data-model.md`, `contracts/`

**Repository law**: Read `AGENTS.md`. Executable work board is **`tasks.yaml`**, not this file.

**Tests**: TDD is required for implementation tasks in this repository (constitution). Include failing-test steps in BE/FE task descriptions / DoD.

## Purpose of this file

`/speckit-tasks` writes this **draft** (`tasks.md`) so humans can review sequencing.

After generating this file, the agent **MUST**:

1. Ensure every work item has a `yaml-task` block (machine-readable).
2. Run:

```bash
python scripts/bridge_tasks_to_yaml.py specs/[###-feature-name]/tasks.md
python scripts/validate_tasks.py specs/[###-feature-name]/tasks.yaml
```

3. Treat `tasks.yaml` as the only board agents execute from.

Do **not** tell implementers to execute from this markdown checklist.

## Role tags (REQUIRED)

Every task description MUST include exactly one role tag:

| Tag | `type` in tasks.yaml | Agent |
|---|---|---|
| `[BE]` | `backend` | Backend |
| `[FE]` | `frontend` | Frontend |
| `[QA]` | `qa` | QA |
| `[INT]` | `integration` | Integration |

Optional markers:

- `[P]` — may run in parallel with other ready tasks (no unfinished deps)
- `[US1]`, `[US2]`, … — user story traceability from `spec.md`

## Machine blocks (REQUIRED)

For **every** task, emit a fenced block with language tag `yaml-task`.

Child IDs MUST use `T{NNN}.{k}` where `{NNN}` matches the feature number (folder `001-…` → `T001`).

Do **not** use flat Spec Kit IDs like `T012` as the final id inside `yaml-task`.

### Backend example

```yaml-task
id: T001.1
parent_id: T001
title: "[BE] Create Login API"
type: backend
status: ready
description: Build POST /api/v1/auth/login for Login screen and Dashboard header.
depends_on: []
used_by_screens:
  - Login
  - Dashboard header
api_contract:
  method: POST
  path: /api/v1/auth/login
  request: {}
  response: {}
validations: {}
processing_logic: []
response_mapping: {}
error_mapping: {}
security_requirements: []
transaction_requirements: []
references:
  - spec.md
  - plan.md
acceptance_criteria:
  - Valid credentials return tokens and user payload
definition_of_done:
  - Unit tests pass
  - Contract tests pass
```

### Frontend UI example (mocks allowed)

```yaml-task
id: T001.2
parent_id: T001
title: "[FE] Create Login UI"
type: frontend
status: ready
description: Build Login UI from design.md using mocks; independent of API completion.
depends_on: []
screen:
  name: Login
  route: /login
design_reference:
  document: design.md
  section: screens
  figma_frame: null
related_api: null
ui_states:
  - initial
  - loading
  - validation_error
  - api_error
  - success
references:
  - spec.md
  - design.md
acceptance_criteria:
  - Matches approved design states
definition_of_done:
  - Component tests pass
  - Accessibility checks pass
```

### Frontend integrate example

```yaml-task
id: T001.3
parent_id: T001
title: "[FE] Integrate Login API"
type: frontend
status: blocked
description: Replace mocks with real API; map success and error states.
depends_on:
  - T001.1
  - T001.2
screen:
  name: Login
  route: /login
design_reference:
  document: design.md
  section: screens
  figma_frame: null
related_api:
  task_id: T001.1
  method: POST
  path: /api/v1/auth/login
ui_states:
  - loading
  - api_error
  - success
data_mapping: {}
error_mapping: {}
references:
  - spec.md
  - design.md
acceptance_criteria:
  - Mock service removed
  - Errors map to UI states
definition_of_done:
  - Integration tests pass
```

### QA / INT examples

```yaml-task
id: T001.4
parent_id: T001
title: "[QA] Verify Login Feature"
type: qa
status: blocked
description: Verify BE, FE, validation, security, and regression for login.
depends_on:
  - T001.3
related_tasks:
  - T001.1
  - T001.2
  - T001.3
test_data: []
test_scenarios: []
expected_results: []
references:
  - spec.md
  - design.md
acceptance_criteria:
  - All critical scenarios pass
definition_of_done:
  - Test report created
```

```yaml-task
id: T001.5
parent_id: T001
title: "[INT] Verify End-to-End Login Flow"
type: integration
status: blocked
description: Verify UI → API → DB → UI for login.
depends_on:
  - T001.4
related_tasks:
  - T001.1
  - T001.2
  - T001.3
  - T001.4
verification_flow: []
data_mapping_checks: []
references:
  - spec.md
  - design.md
acceptance_criteria:
  - Complete flow works with real services
definition_of_done:
  - End-to-end evidence recorded
```

## Human checklist (optional mirror)

Keep a short checklist for readability. IDs MUST match `yaml-task` blocks.

### Phase A: Foundational / Setup (only if plan requires)

- [ ] T001.1 [BE] [P] … 

### Phase B: Per user story (BE / FE first, then integrate)

- [ ] T001.2 [FE] [P] [US1] …
- [ ] T001.3 [FE] [US1] … (depends on BE + FE UI)

### Phase C: Verification

- [ ] T001.4 [QA] …
- [ ] T001.5 [INT] …

## Generation rules for `/speckit-tasks`

1. Load `plan.md`, `spec.md`, and `design.md` when UI exists. If UI exists and `design.md` is missing, add a blocked note and do not mark FE production tasks `ready`.
2. Prefer **one BE + one FE UI + one FE integrate + one QA + one INT** per user story slice unless the plan clearly needs more.
3. BE and FE UI may be `ready` in parallel when the API contract is clear.
4. FE integrate / QA / INT start as `blocked` with `depends_on` filled.
5. TDD: BE/FE acceptance or DoD must mention failing tests first.
6. After writing `tasks.md`, run the bridge + validator commands above.
7. Do not instruct anyone to run `/speckit-implement` against this draft.

## Feature header for the bridge

Put this near the top of the generated file (required):

```yaml-feature
id: T001
title: User Login
type: feature
status: todo
description: Allow users to sign in and reach Dashboard with a valid auth state.
related_screens: []
references:
  - spec.md
  - design.md
  - plan.md
acceptance_criteria:
  - Valid user can sign in successfully
```
