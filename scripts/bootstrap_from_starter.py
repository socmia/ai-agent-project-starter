#!/usr/bin/env python3
"""Apply the AI Agent Project Starter pack onto a Spec Kit project.

One-time on your machine:
  - uv tool install specify-cli
  - Install Superpowers in Cursor (user-level plugin)

Each new project:
  specify init --here --integration cursor-agent --force --script ps
  python /path/to/ai-agent-project-starter/scripts/bootstrap_from_starter.py .

Or set STARTER_ROOT and run from anywhere:
  set STARTER_ROOT=E:\\ai-agent-project-starter
  python %STARTER_ROOT%\\scripts\\bootstrap_from_starter.py C:\\work\\my-app
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

STARTER_ROOT = Path(
    os.environ.get("STARTER_ROOT", Path(__file__).resolve().parents[1])
).resolve()

# (relative source under starter, relative dest under target, required?)
COPY_FILES: list[tuple[str, str]] = [
    ("AGENTS.md", "AGENTS.md"),
    ("requirements.txt", "requirements.txt"),
    ("schemas/tasks.schema.json", "schemas/tasks.schema.json"),
    ("templates/spec.template.md", "templates/spec.template.md"),
    ("templates/design.template.md", "templates/design.template.md"),
    ("templates/tasks.template.yaml", "templates/tasks.template.yaml"),
    ("scripts/validate_tasks.py", "scripts/validate_tasks.py"),
    ("scripts/bridge_tasks_to_yaml.py", "scripts/bridge_tasks_to_yaml.py"),
    ("scripts/fixtures/sample-tasks.md", "scripts/fixtures/sample-tasks.md"),
    (
        ".specify/memory/constitution.md",
        ".specify/memory/constitution.md",
    ),
    (
        ".specify/templates/overrides/spec-template.md",
        ".specify/templates/overrides/spec-template.md",
    ),
    (
        ".specify/templates/overrides/plan-template.md",
        ".specify/templates/overrides/plan-template.md",
    ),
    (
        ".specify/templates/overrides/tasks-template.md",
        ".specify/templates/overrides/tasks-template.md",
    ),
    (
        ".cursor/rules/agent-orchestration.mdc",
        ".cursor/rules/agent-orchestration.mdc",
    ),
    (
        ".github/workflows/validate-specs.yml",
        ".github/workflows/validate-specs.yml",
    ),
]

OPTIONAL_SAMPLE = [
    ("specs/001-authentication/spec.md", "specs/001-authentication/spec.md"),
    ("specs/001-authentication/design.md", "specs/001-authentication/design.md"),
    ("specs/001-authentication/tasks.yaml", "specs/001-authentication/tasks.yaml"),
]


def copy_file(src: Path, dest: Path, force: bool) -> str:
    if not src.is_file():
        return f"skip missing source: {src}"
    if dest.exists() and not force:
        return f"keep existing: {dest}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return f"wrote: {dest}"


def ensure_specify(target: Path, run_init: bool, force: bool) -> None:
    specify_dir = target / ".specify"
    skills_dir = target / ".cursor" / "skills"
    if specify_dir.is_dir() and skills_dir.is_dir():
        print("Spec Kit already present (.specify + .cursor/skills)")
        return
    if not run_init:
        raise SystemExit(
            "Target is missing Spec Kit layout. Re-run with --init "
            "or run: specify init --here --integration cursor-agent --force --script ps"
        )
    cmd = [
        "specify",
        "init",
        "--here",
        "--integration",
        "cursor-agent",
        "--script",
        "ps",
        "--ignore-agent-tools",
    ]
    if force or any(target.iterdir()):
        cmd.append("--force")
    print("Running:", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=target, check=True)


def install_preset(target: Path) -> None:
    preset = STARTER_ROOT / "packaging" / "agent-multi-agent-sdd"
    if not (preset / "preset.yml").is_file():
        print("Preset package missing; skipping specify preset add")
        return
    cmd = ["specify", "preset", "add", "--dev", str(preset), "--priority", "5"]
    print("Running:", " ".join(cmd), flush=True)
    try:
        subprocess.run(cmd, cwd=target, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"Warning: could not install preset automatically: {exc}", flush=True)
        print(f"Install later with: specify preset add --dev {preset}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bootstrap a project with the AI Agent starter pack"
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Target project directory (created if missing)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing starter files in the target",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Run specify init --integration cursor-agent if Spec Kit is missing",
    )
    parser.add_argument(
        "--with-sample",
        action="store_true",
        help="Also copy specs/001-authentication sample feature",
    )
    parser.add_argument(
        "--skip-preset",
        action="store_true",
        help="Do not run specify preset add --dev",
    )
    args = parser.parse_args(argv)

    if not STARTER_ROOT.is_dir():
        print(f"STARTER_ROOT not found: {STARTER_ROOT}", file=sys.stderr)
        return 2

    target = args.target.resolve()
    target.mkdir(parents=True, exist_ok=True)

    ensure_specify(target, run_init=args.init, force=args.force)

    print(f"Starter: {STARTER_ROOT}")
    print(f"Target:  {target}")
    for rel_src, rel_dest in COPY_FILES:
        status = copy_file(STARTER_ROOT / rel_src, target / rel_dest, args.force)
        print(f"- {status}")

    if args.with_sample:
        for rel_src, rel_dest in OPTIONAL_SAMPLE:
            status = copy_file(STARTER_ROOT / rel_src, target / rel_dest, args.force)
            print(f"- {status}")

    if not args.skip_preset:
        install_preset(target)

    readme_stub = target / "README.md"
    if not readme_stub.exists():
        readme_stub.write_text(
            "# Project\n\n"
            "Bootstrapped with AI Agent Project Starter.\n\n"
            "Read `AGENTS.md` before coding. Workflow: Spec Kit → "
            "`bridge_tasks_to_yaml.py` → `tasks.yaml`.\n",
            encoding="utf-8",
        )
        print(f"- wrote: {readme_stub}")

    print("\nDone. Next:")
    print("  1. Open the project in Cursor (Superpowers plugin should already be installed user-wide)")
    print("  2. pip install -r requirements.txt")
    print("  3. /speckit-constitution  # refresh if needed")
    print("  4. Start features with /speckit-specify")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
