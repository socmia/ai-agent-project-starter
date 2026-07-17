# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: User description: "$ARGUMENTS"

## Repository constraints

- Follow `AGENTS.md` and `.specify/memory/constitution.md`.
- This file is WHAT/WHY only — no implementation checklist.
- If the feature has UI, create or update `design.md` in the same feature folder before FE production work.
- Executable tasks live in `tasks.yaml` (bridged from Spec Kit drafts).

## User Scenarios & Testing *(mandatory)*

<!--
  User stories MUST be prioritized (P1, P2, P3...).
  Each story MUST be independently testable as an MVP slice.
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value]

**Independent Test**: [How to verify this story alone]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value]

**Independent Test**: [How to verify this story alone]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed]

### Edge Cases

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## UI Design Gate *(mandatory when feature has UI)*

- [ ] `design.md` exists for this feature
- [ ] Screens and routes listed below match `design.md`
- [ ] FE production tasks remain `blocked` until design is approved

If the feature has **no UI**, write `N/A — no UI` in this section.

### Related screens

| Screen | Route | Purpose | Design section |
|---|---|---|---|
| ... | ... | ... | design.md#... |

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST [specific capability]
- **FR-002**: System MUST [specific capability]
- **FR-003**: Users MUST be able to [key interaction]

*Mark unknowns explicitly:*

- **FR-00X**: System MUST [NEEDS CLARIFICATION: …]

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [Meaning, key attributes — no implementation]
- **[Entity 2]**: [Relationships]

### Input validation & business rules *(align with project templates)*

- Document field-level validation, normalization, and business rules here when known.
- Prefer clarity over premature API shapes; detailed contracts belong in `plan.md` / backend tasks.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [Measurable metric]
- **SC-002**: [Measurable metric]
- **SC-003**: [User/business outcome]

## Assumptions

- [Assumption about users]
- [Assumption about scope]
- [Dependency on existing systems]
