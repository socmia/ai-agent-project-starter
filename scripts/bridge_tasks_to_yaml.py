#!/usr/bin/env python3
"""Bridge Spec Kit tasks.md drafts into executable tasks.yaml.

Parses:
  - ```yaml-feature ... ``` blocks (feature header)
  - ```yaml-task ... ``` blocks (preferred child tasks)
  - checklist lines with [BE]/[FE]/[QA]/[INT] as fallback

Usage:
  python scripts/bridge_tasks_to_yaml.py specs/001-authentication/tasks.md
  python scripts/bridge_tasks_to_yaml.py specs/001-authentication/tasks.md --force
  python scripts/bridge_tasks_to_yaml.py specs/001-authentication/tasks.md --dry-run
"""

from __future__ import annotations

import argparse
import re
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
EMPTY_EXECUTION = {
    "assigned_agent": None,
    "started_at": None,
    "completed_at": None,
    "changed_files": [],
    "commands_executed": [],
    "test_results": [],
    "notes": [],
    "blockers": [],
}

ROLE_TO_TYPE = {
    "BE": "backend",
    "FE": "frontend",
    "QA": "qa",
    "INT": "integration",
}

FENCE_RE = re.compile(
    r"```(?P<lang>yaml-feature|yaml-task)\s*\n(?P<body>.*?)```",
    re.DOTALL | re.IGNORECASE,
)
CHECKLIST_RE = re.compile(
    r"^-\s*\[[ xX]\]\s+(?P<body>.+)$",
    re.MULTILINE,
)
ROLE_RE = re.compile(r"\[(?P<role>BE|FE|QA|INT)\]")
FEATURE_NUM_RE = re.compile(r"(?:^|/)(?P<num>\d{3})-")
CHILD_ID_RE = re.compile(r"^T(?P<num>\d{3})\.(?P<seq>\d+)$")
FLAT_ID_RE = re.compile(r"^T(?P<num>\d+)$")


class BridgeError(ValueError):
    pass


def load_yaml_fragment(text: str) -> Any:
    data = yaml.safe_load(text)
    if data is None:
        raise BridgeError("Empty YAML block")
    return data


def derive_feature_id(
    tasks_md: Path,
    explicit: str | None,
    feature_block: dict[str, Any] | None = None,
) -> str:
    if explicit:
        if not re.fullmatch(r"T\d{3}", explicit):
            raise BridgeError(f"Invalid --feature-id {explicit!r}; expected TNNN")
        return explicit
    if feature_block and isinstance(feature_block.get("id"), str):
        feature_id = feature_block["id"]
        if re.fullmatch(r"T\d{3}", feature_id):
            return feature_id
        raise BridgeError(f"Invalid yaml-feature id {feature_id!r}; expected TNNN")
    match = FEATURE_NUM_RE.search(tasks_md.as_posix())
    if not match:
        raise BridgeError(
            "Cannot derive feature id from path or yaml-feature; pass --feature-id T001"
        )
    return f"T{match.group('num')}"


def default_feature(feature_id: str, title: str | None = None) -> dict[str, Any]:
    return {
        "id": feature_id,
        "title": title or "Feature",
        "type": "feature",
        "status": "todo",
        "description": "Replace with feature description from spec.md.",
        "related_screens": [],
        "references": ["spec.md"],
        "acceptance_criteria": ["Replace with feature acceptance criteria"],
    }


def empty_task_scaffold(task_type: str, feature_id: str, child_id: str, title: str) -> dict[str, Any]:
    base: dict[str, Any] = {
        "id": child_id,
        "parent_id": feature_id,
        "title": title,
        "type": task_type,
        "status": "todo",
        "description": title,
        "depends_on": [],
        "references": ["spec.md"],
        "acceptance_criteria": ["Replace with acceptance criteria"],
        "definition_of_done": ["Tests pass"],
        "execution": deepcopy(EMPTY_EXECUTION),
    }
    if task_type == "backend":
        base.update(
            {
                "used_by_screens": [],
                "api_contract": {
                    "method": "POST",
                    "path": "/api/v1/example",
                    "request": {},
                    "response": {},
                },
                "validations": {},
                "processing_logic": [],
                "response_mapping": {},
                "error_mapping": {},
                "security_requirements": [],
                "transaction_requirements": [],
            }
        )
    elif task_type == "frontend":
        base.update(
            {
                "screen": {"name": "Example", "route": "/example"},
                "design_reference": {
                    "document": "design.md",
                    "section": "screens",
                    "figma_frame": None,
                },
                "related_api": None,
                "ui_states": [
                    "initial",
                    "loading",
                    "validation_error",
                    "api_error",
                    "success",
                ],
                "validations": {},
                "animations": [],
                "mock_data": {},
                "responsive_requirements": [],
                "accessibility_requirements": [],
            }
        )
        if "design.md" not in base["references"]:
            base["references"] = ["spec.md", "design.md"]
    elif task_type == "qa":
        base.update(
            {
                "related_tasks": [],
                "test_data": [],
                "test_scenarios": [],
                "expected_results": [],
            }
        )
    elif task_type == "integration":
        base.update(
            {
                "related_tasks": [],
                "verification_flow": [],
                "data_mapping_checks": [],
            }
        )
    else:
        raise BridgeError(f"Unsupported task type: {task_type}")
    return base


def infer_type_from_title(title: str) -> str | None:
    role = ROLE_RE.search(title)
    if role:
        return ROLE_TO_TYPE[role.group("role")]
    lowered = title.lower()
    if "[be]" in lowered or "create api" in lowered or "backend" in lowered:
        return "backend"
    if "[fe]" in lowered or " create ui" in lowered or "frontend" in lowered:
        return "frontend"
    if "[qa]" in lowered or "verify" in lowered and "qa" in lowered:
        return "qa"
    if "[int]" in lowered or "end-to-end" in lowered or "e2e" in lowered:
        return "integration"
    return None


def normalize_child_id(raw_id: str | None, feature_id: str, sequence: int) -> str:
    if raw_id and CHILD_ID_RE.fullmatch(raw_id):
        return raw_id
    if raw_id and FLAT_ID_RE.fullmatch(raw_id):
        # Flat Spec Kit ids are remapped into child sequence order.
        return f"{feature_id}.{sequence}"
    return f"{feature_id}.{sequence}"


def merge_task(scaffold: dict[str, Any], incoming: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(scaffold)
    for key, value in incoming.items():
        if key == "execution" and isinstance(value, dict):
            execution = deepcopy(EMPTY_EXECUTION)
            execution.update(value)
            merged["execution"] = execution
        else:
            merged[key] = value
    if "execution" not in merged:
        merged["execution"] = deepcopy(EMPTY_EXECUTION)
    return merged


def parse_blocks(text: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    feature: dict[str, Any] | None = None
    tasks: list[dict[str, Any]] = []
    for match in FENCE_RE.finditer(text):
        lang = match.group("lang").lower()
        body = match.group("body")
        data = load_yaml_fragment(body)
        if not isinstance(data, dict):
            raise BridgeError(f"{lang} block must be a mapping")
        if lang == "yaml-feature":
            feature = data
        else:
            tasks.append(data)
    return feature, tasks


def parse_checklist_fallback(text: str) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for match in CHECKLIST_RE.finditer(text):
        body = match.group("body").strip()
        # Skip lines that are clearly non-task prose
        if body.startswith("http") or len(body) < 3:
            continue
        id_match = re.match(r"(T\d+(?:\.\d+)?)\s+(.*)$", body)
        if id_match:
            raw_id, rest = id_match.group(1), id_match.group(2).strip()
        else:
            raw_id, rest = None, body
        task_type = infer_type_from_title(rest) or infer_type_from_title(body)
        if not task_type:
            continue
        title = rest if ROLE_RE.search(rest) else f"[{next(k for k, v in ROLE_TO_TYPE.items() if v == task_type)}] {rest}"
        tasks.append(
            {
                "id": raw_id,
                "title": title,
                "type": task_type,
                "description": rest,
            }
        )
    return tasks


def apply_default_statuses(tasks: list[dict[str, Any]]) -> None:
    """Fill status/depends_on when authors omitted them."""
    by_type: dict[str, list[str]] = {
        "backend": [],
        "frontend": [],
        "qa": [],
        "integration": [],
    }
    for task in tasks:
        by_type.setdefault(task["type"], []).append(task["id"])

    be_ids = by_type.get("backend", [])
    fe_ids = by_type.get("frontend", [])
    # Heuristic: first FE is UI (ready), later FE that mention integrate depend on BE+first FE
    for task in tasks:
        if task.get("depends_on") is None:
            task["depends_on"] = []
        if task.get("status"):
            continue
        title = str(task.get("title", "")).lower()
        if task["type"] in {"backend"}:
            task["status"] = "ready"
        elif task["type"] == "frontend":
            if "integrat" in title and be_ids:
                deps = []
                if be_ids:
                    deps.append(be_ids[0])
                ui_candidates = [fid for fid in fe_ids if fid != task["id"]]
                if ui_candidates:
                    deps.append(ui_candidates[0])
                task["depends_on"] = deps or task["depends_on"]
                task["status"] = "blocked" if task["depends_on"] else "ready"
                if be_ids and not task.get("related_api"):
                    task["related_api"] = {
                        "task_id": be_ids[0],
                        "method": "POST",
                        "path": "/api/v1/example",
                    }
            else:
                task["status"] = "ready"
        elif task["type"] == "qa":
            upstream = [t["id"] for t in tasks if t["type"] in {"backend", "frontend"}]
            task["depends_on"] = task["depends_on"] or upstream[-1:]
            task["related_tasks"] = task.get("related_tasks") or upstream
            task["status"] = "blocked" if task["depends_on"] else "ready"
        elif task["type"] == "integration":
            upstream = [t["id"] for t in tasks if t["type"] != "integration"]
            qa_ids = by_type.get("qa", [])
            task["depends_on"] = task["depends_on"] or (qa_ids[-1:] or upstream[-1:])
            task["related_tasks"] = task.get("related_tasks") or upstream
            task["status"] = "blocked" if task["depends_on"] else "ready"
        else:
            task["status"] = "todo"


def build_document(
    text: str,
    feature_id: str,
    feature_title: str | None,
) -> dict[str, Any]:
    feature_block, task_blocks = parse_blocks(text)
    if not task_blocks:
        task_blocks = parse_checklist_fallback(text)
    if not task_blocks:
        raise BridgeError(
            "No yaml-task blocks or role-tagged checklist items found in tasks.md"
        )

    feature = default_feature(feature_id, feature_title)
    if feature_block:
        feature.update(feature_block)
    feature["id"] = feature_id
    feature["type"] = "feature"
    feature.setdefault("references", ["spec.md"])
    feature.setdefault("acceptance_criteria", ["Replace with feature acceptance criteria"])
    feature.setdefault("status", "todo")
    feature.setdefault("description", feature.get("title", "Feature"))

    tasks: list[dict[str, Any]] = []
    for index, incoming in enumerate(task_blocks, start=1):
        title = str(incoming.get("title") or incoming.get("description") or f"Task {index}")
        task_type = incoming.get("type") or infer_type_from_title(title)
        if not task_type:
            raise BridgeError(
                f"Task {index} missing type and role tag in title: {title!r}"
            )
        child_id = normalize_child_id(
            str(incoming["id"]) if incoming.get("id") else None,
            feature_id,
            index,
        )
        scaffold = empty_task_scaffold(task_type, feature_id, child_id, title)
        merged = merge_task(scaffold, incoming)
        merged["id"] = child_id
        merged["parent_id"] = feature_id
        merged["type"] = task_type
        tasks.append(merged)

    apply_default_statuses(tasks)
    return {"feature": feature, "tasks": tasks}


def dump_yaml(document: dict[str, Any]) -> str:
    return yaml.safe_dump(
        document,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=100,
    )


def validate_document(path: Path) -> int:
    # Import lazily so bridge still works if validator path changes.
    sys.path.insert(0, str(ROOT / "scripts"))
    from validate_tasks import schema_errors, semantic_errors, load_yaml

    document = load_yaml(path)
    errors = schema_errors(document)
    if not errors:
        errors.extend(semantic_errors(document))
    if errors:
        print(f"Validation failed: {path}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Validation passed: {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert Spec Kit tasks.md draft into tasks.yaml"
    )
    parser.add_argument(
        "tasks_md",
        type=Path,
        help="Path to tasks.md (or feature directory containing tasks.md)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output tasks.yaml path (default: beside tasks.md)",
    )
    parser.add_argument("--feature-id", default=None, help="Feature id like T001")
    parser.add_argument("--feature-title", default=None, help="Feature title override")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing tasks.yaml",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print YAML to stdout without writing",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="Do not run validate_tasks.py after write",
    )
    args = parser.parse_args(argv)

    tasks_md = args.tasks_md.resolve()
    if tasks_md.is_dir():
        tasks_md = tasks_md / "tasks.md"
    if not tasks_md.is_file():
        print(f"tasks.md not found: {tasks_md}", file=sys.stderr)
        return 2

    output = (args.output or tasks_md.with_name("tasks.yaml")).resolve()
    if output.exists() and not args.force and not args.dry_run:
        print(
            f"Refusing to overwrite existing {output} (pass --force)",
            file=sys.stderr,
        )
        return 2

    text = tasks_md.read_text(encoding="utf-8")
    try:
        feature_block, _ = parse_blocks(text)
        feature_id = derive_feature_id(tasks_md, args.feature_id, feature_block)
        document = build_document(text, feature_id, args.feature_title)
    except BridgeError as exc:
        print(f"Bridge failed: {exc}", file=sys.stderr)
        return 1
    except yaml.YAMLError as exc:
        print(f"Invalid YAML in tasks.md blocks: {exc}", file=sys.stderr)
        return 1

    rendered = dump_yaml(document)
    if args.dry_run:
        print(rendered)
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")
    print(f"Wrote {output} ({len(document['tasks'])} tasks)")

    if args.skip_validate:
        return 0
    return validate_document(output)


if __name__ == "__main__":
    raise SystemExit(main())
