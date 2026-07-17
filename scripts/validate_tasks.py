from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "tasks.schema.json"
DONE_STATUSES = {"done"}
ACTIVE_STATUSES = {"in_progress", "review", "done"}


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        value = yaml.safe_load(file)
    if not isinstance(value, dict):
        raise ValueError("YAML root must be an object")
    return value


def load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def schema_errors(document: dict[str, Any]) -> list[str]:
    validator = Draft202012Validator(load_schema())
    errors = []
    for error in sorted(validator.iter_errors(document), key=lambda item: list(item.path)):
        location = ".".join(str(part) for part in error.path) or "root"
        errors.append(f"{location}: {error.message}")
    return errors


def detect_cycle(tasks_by_id: dict[str, dict[str, Any]]) -> list[str]:
    visiting: set[str] = set()
    visited: set[str] = set()
    errors: list[str] = []

    def visit(task_id: str, path: list[str]) -> None:
        if task_id in visited:
            return
        if task_id in visiting:
            cycle_start = path.index(task_id) if task_id in path else 0
            cycle = path[cycle_start:] + [task_id]
            errors.append("Dependency cycle: " + " -> ".join(cycle))
            return
        visiting.add(task_id)
        for dependency in tasks_by_id[task_id].get("depends_on", []):
            if dependency in tasks_by_id:
                visit(dependency, path + [task_id])
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks_by_id:
        visit(task_id, [])
    return errors


def semantic_errors(document: dict[str, Any]) -> list[str]:
    feature = document["feature"]
    tasks = document["tasks"]
    tasks_by_id = {task["id"]: task for task in tasks}
    all_ids = {feature["id"], *tasks_by_id.keys()}
    errors: list[str] = []

    if len(tasks_by_id) != len(tasks):
        errors.append("Duplicate task IDs found")

    for task in tasks:
        task_id = task["id"]
        if task["parent_id"] != feature["id"]:
            errors.append(f"{task_id}: parent_id must be {feature['id']}")

        for dependency in task.get("depends_on", []):
            if dependency not in all_ids:
                errors.append(f"{task_id}: unknown dependency {dependency}")
            if dependency == task_id:
                errors.append(f"{task_id}: task cannot depend on itself")

        dependency_tasks = [tasks_by_id[d] for d in task.get("depends_on", []) if d in tasks_by_id]
        dependencies_done = all(item["status"] in DONE_STATUSES for item in dependency_tasks)

        if task["status"] == "blocked" and not task.get("depends_on") and not task["execution"].get("blockers"):
            errors.append(f"{task_id}: blocked task needs dependencies or execution.blockers")

        if task["status"] == "ready" and task.get("depends_on") and not dependencies_done:
            errors.append(f"{task_id}: ready task has unfinished dependencies")

        if task["status"] in ACTIVE_STATUSES:
            execution = task["execution"]
            if not execution.get("assigned_agent"):
                errors.append(f"{task_id}: {task['status']} task requires assigned_agent")
            if not execution.get("started_at"):
                errors.append(f"{task_id}: {task['status']} task requires started_at")

        if task["status"] == "done":
            execution = task["execution"]
            if not execution.get("completed_at"):
                errors.append(f"{task_id}: done task requires completed_at")
            if task["type"] not in {"qa", "integration"} and not execution.get("changed_files"):
                errors.append(f"{task_id}: done implementation task requires changed_files")
            if not execution.get("test_results"):
                errors.append(f"{task_id}: done task requires test_results")
            if execution.get("blockers"):
                errors.append(f"{task_id}: done task cannot have unresolved blockers")

        if task["type"] == "frontend" and task.get("related_api"):
            api_task_id = task["related_api"].get("task_id")
            if api_task_id and api_task_id not in tasks_by_id:
                errors.append(f"{task_id}: related_api.task_id {api_task_id} does not exist")
            elif api_task_id and tasks_by_id[api_task_id]["type"] != "backend":
                errors.append(f"{task_id}: related_api.task_id must reference a backend task")

    errors.extend(detect_cycle(tasks_by_id))
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_tasks.py <tasks.yaml>")
        return 2

    task_path = Path(sys.argv[1]).resolve()
    try:
        document = load_yaml(task_path)
    except Exception as exc:
        print(f"Cannot load {task_path}: {exc}")
        return 1

    errors = schema_errors(document)
    if not errors:
        errors.extend(semantic_errors(document))

    if errors:
        print(f"Validation failed: {task_path}")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Validation passed: {task_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
