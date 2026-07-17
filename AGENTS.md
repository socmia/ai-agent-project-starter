# AI Agent Instructions

## Purpose

This repository uses structured feature specifications and task files so Backend, Frontend, QA, and Integration agents can work consistently and in parallel.

It also integrates two skill systems:

- **Spec Kit** (`/speckit-*`) — create and refine specs, plans, and quality checks.
- **Superpowers** — brainstorming, TDD, debugging, review, and subagent execution habits.

`AGENTS.md` is the project law. Skills help; they must not override this file.

## Authority order

When instructions conflict, follow this order:

1. Explicit user instruction in the current conversation
2. `AGENTS.md`
3. `.specify/memory/constitution.md`
4. Feature artifacts under `specs/<feature>/` (`spec.md`, `design.md`, `tasks.yaml`, then `plan.md` if present)
5. Spec Kit skills (`.cursor/skills/speckit-*`)
6. Superpowers skills
7. Model default behavior

## Source of truth

| Concern | Source of truth | Notes |
|---|---|---|
| Business requirements | `specs/<feature>/spec.md` | WHAT / WHY only |
| UI design | `specs/<feature>/design.md` | Required for UI features |
| Technical plan | `specs/<feature>/plan.md` | Created by Spec Kit; advisory for implementation detail |
| Work assignment & status | `specs/<feature>/tasks.yaml` | **Only** executable task board |
| Project principles | `.specify/memory/constitution.md` | Filled once via `/speckit-constitution` |

Do **not** treat these as executable task boards:

- Spec Kit `tasks.md`
- Superpowers plans under `docs/superpowers/plans/`
- Ad-hoc todo lists in chat

If Spec Kit or Superpowers generates a draft task list, convert it into `tasks.yaml` before implementation.

## Mandatory reading order

Before changing code, every agent must read:

1. `AGENTS.md`
2. `.specify/memory/constitution.md` when present and non-placeholder
3. `specs/<feature>/spec.md`
4. `specs/<feature>/design.md` when the feature has UI
5. `specs/<feature>/plan.md` when present
6. `specs/<feature>/tasks.yaml`
7. The selected task and all referenced sections

## Combined workflow (Spec Kit + Superpowers)

Use this sequence for a new feature:

```text
1. Superpowers brainstorming
   - Clarify intent, constraints, success criteria
   - Get user approval of the approach
   - Do not write production code yet

2. /speckit-constitution   (project-level, once or when principles change)

3. /speckit-specify
   - Write/update specs/<feature>/spec.md
   - Keep business language; no implementation checklist

4. design.md
   - Required when the feature has UI
   - Use templates/design.template.md
   - If design is not approved, keep FE production tasks blocked

5. /speckit-clarify        (optional, if requirements are still ambiguous)

6. /speckit-plan
   - Write/update specs/<feature>/plan.md
   - Capture stack, structure, contracts, research notes

7. Bridge to tasks.yaml    (required before coding)
   - Prefer `/speckit-tasks` (uses `.specify/templates/overrides/tasks-template.md`)
     so `tasks.md` contains `yaml-feature` / `yaml-task` blocks with [BE]/[FE]/[QA]/[INT]
   - Or hand-author `tasks.yaml` from `templates/tasks.template.yaml`
   - Convert draft → executable board:
     `python scripts/bridge_tasks_to_yaml.py specs/<feature>/tasks.md --force`
   - Validate:
     `python scripts/validate_tasks.py specs/<feature>/tasks.yaml`
   - Spec Kit `tasks.md` remains a draft only — not the work board

8. /speckit-analyze        (optional quality gate)
9. /speckit-checklist      (optional requirements quality gate)

10. Execute from tasks.yaml
    - One ready task matching the agent role
    - Superpowers TDD for implementation tasks
    - Superpowers systematic-debugging for failures
    - Move implementation tasks to review, not done

11. QA / Integration agents
    - Verify acceptance criteria and DoD
    - Only then mark tasks done
```

### Skill usage rules

**Allowed / expected**

- `/speckit-constitution`, `/speckit-specify`, `/speckit-clarify`, `/speckit-plan`
- `/speckit-analyze`, `/speckit-checklist`, `/speckit-converge`, `/speckit-taskstoissues`
- Superpowers: brainstorming, test-driven-development, systematic-debugging, requesting/receiving code review, verification-before-completion, dispatching-parallel-agents, using-git-worktrees

**Restricted**

- Do **not** use `/speckit-implement` as the default executor. It walks Spec Kit `tasks.md` and bypasses role/status rules. Prefer executing one `ready` task from `tasks.yaml`.
- Do **not** use Superpowers `writing-plans` / `executing-plans` as a second task board. If a detailed bite-sized plan helps, keep it under the feature folder or in notes, then sync status back to `tasks.yaml`.
- Do **not** save durable specs to `docs/superpowers/specs/` for this repo. Durable specs live under `specs/<feature>/`.

### Artifact location map

| Skill default | Use in this repo instead |
|---|---|
| Superpowers `docs/superpowers/specs/...-design.md` | `specs/<feature>/spec.md` and `design.md` |
| Superpowers `docs/superpowers/plans/...md` | `specs/<feature>/plan.md` + `tasks.yaml` |
| Spec Kit `tasks.md` | Draft only → convert to `tasks.yaml` |

## Task hierarchy

Each feature has one parent task and multiple child tasks.

Example:

- `T001` — User Login
- `T001.1` — `[BE] Create Login API`
- `T001.2` — `[FE] Create Login UI`
- `T001.3` — `[FE] Integrate Login API`
- `T001.4` — `[QA] Verify Login Feature`
- `T001.5` — `[INT] Verify End-to-End Login Flow`

## Allowed task types

- `backend`
- `frontend`
- `qa`
- `integration`

## Allowed statuses

- `todo`
- `ready`
- `in_progress`
- `blocked`
- `review`
- `done`

## Status workflow

- Dependencies are not complete: `blocked`
- Dependencies are complete: `ready`
- Agent starts work: `in_progress`
- Implementation and agent-owned tests pass: `review`
- Independent verification passes: `done`

An implementation agent must not mark its own task as `done` unless the project explicitly allows it.

## General rules

- Do not invent a new task format.
- Do not remove required fields from `tasks.yaml`.
- Do not change business acceptance criteria without documenting the change.
- Do not change API contracts silently.
- Do not start a blocked task.
- Do not implement UI without reading `design.md` or the referenced design source.
- Do not log passwords, access tokens, refresh tokens, secrets, or sensitive personal data.
- Run task validation before and after editing `tasks.yaml`.
- For implementation tasks: write a failing test first (TDD), then minimal code to pass.
- Select only one `ready` task that matches your role per work session unless the user explicitly assigns multiple.

## Backend agent

May:

- Implement backend tasks.
- Update backend task execution results.
- Add backend tests and technical notes.

Must include in backend tasks:

- Screens that use the API.
- API contract.
- Validation rules.
- Processing logic.
- Response-to-UI mapping.
- Error mapping.
- Security and transaction requirements.
- Tests and definition of done.

Must not:

- Redesign UI.
- Mark Frontend, QA, or Integration tasks as complete.
- Change API contracts without updating related tasks and references.

## Frontend agent

May:

- Build UI from design references using mocks.
- Implement frontend validation, animation, responsive behavior, accessibility, and API integration.
- Update frontend task execution results.

Must include in frontend tasks:

- Screen and route.
- Design reference.
- Related backend API.
- UI states.
- Request and response mapping.
- Error mapping.
- Responsive and accessibility requirements.
- Tests and definition of done.

Must not:

- Guess fields not present in the API contract.
- Change backend contracts silently.
- Mark Backend, QA, or Integration tasks as complete.

## QA agent

May:

- Add or refine test scenarios.
- Execute API, UI, security, regression, and end-to-end tests.
- Move reviewed tasks to `done` when all acceptance criteria pass.

Must not:

- Change implementation only to make a test pass without recording the defect.
- Weaken acceptance criteria.

## Integration agent

Must verify the complete chain:

UI → Frontend state → API → Backend logic → Database → UI rendering

## Required execution record

Each child task must contain:

- Assigned agent.
- Start and completion time.
- Changed files.
- Commands executed.
- Test results.
- Notes.
- Blockers.

## Validation and bridge commands

```bash
# Spec Kit draft → executable board
python scripts/bridge_tasks_to_yaml.py specs/<feature>/tasks.md --force

# Validate executable board
python scripts/validate_tasks.py specs/<feature>/tasks.yaml

# Fixture smoke test
python scripts/bridge_tasks_to_yaml.py scripts/fixtures/sample-tasks.md --output scripts/fixtures/sample-tasks.yaml --force
```
