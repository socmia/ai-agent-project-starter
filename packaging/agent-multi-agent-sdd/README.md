# Agent Multi-Agent SDD (Spec Kit Preset)

Spec Kit preset used by **AI Agent Project Starter**.

It overrides:

- `spec-template` — UI design gate + AGENTS constraints
- `plan-template` — `tasks.yaml` as executable SSOT
- `tasks-template` — `[BE]/[FE]/[QA]/[INT]` + `yaml-task` blocks for the bridge script

## Install into an existing Spec Kit project

```bash
specify preset add --dev /path/to/ai-agent-project-starter/packaging/agent-multi-agent-sdd
```

Or after publishing a release zip:

```bash
specify preset add --from https://github.com/<org>/ai-agent-project-starter/archive/refs/tags/vX.Y.Z.zip
```

> Prefer `scripts/bootstrap_from_starter.py` for full pack (AGENTS.md, bridge, schema, Cursor rule). This preset only covers Spec Kit templates.

## Verify

```bash
specify preset list
specify preset resolve spec-template
specify preset resolve plan-template
specify preset resolve tasks-template
```
