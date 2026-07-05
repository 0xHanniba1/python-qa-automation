#!/usr/bin/env python3
"""Validate generated Python QA automation projects."""

import argparse
import ast
import importlib.util
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path


def validate_python(root):
    errors = {}
    for path in sorted(root.rglob("*.py")):
        if any(part in {".venv", "venv", "__pycache__"} for part in path.parts):
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors[str(path)] = f"syntax error: {exc}"
    return errors


def validate_pyproject(root):
    path = root / "pyproject.toml"
    if not path.exists():
        return {"pyproject.toml": "missing pyproject.toml"}
    try:
        tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return {"pyproject.toml": f"TOML error: {exc}"}
    return {}


def project_dependencies(root):
    path = root / "pyproject.toml"
    if not path.exists():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError:
        return []
    return data.get("project", {}).get("dependencies", [])


def dependency_module_name(requirement):
    package = requirement.split(";", 1)[0].strip()
    package = package.split("[", 1)[0]
    package = package.split(">", 1)[0].split("<", 1)[0].split("=", 1)[0]
    package = package.split("!", 1)[0].split("~", 1)[0].strip()
    mapping = {
        "pytest-playwright": "pytest_playwright",
    }
    return mapping.get(package, package.replace("-", "_"))


def missing_dependencies(root):
    missing = []
    for requirement in project_dependencies(root):
        module_name = dependency_module_name(requirement)
        if module_name == "pytest":
            continue
        if importlib.util.find_spec(module_name) is None:
            missing.append(module_name)
    return missing


def run_collect(root):
    missing = missing_dependencies(root)
    if missing:
        return {}, {
            "pytest --collect-only": (
                "skipped: missing project dependencies: " + ", ".join(sorted(missing))
            )
        }

    env = os.environ.copy()
    src = root / "src"
    if src.exists():
        existing = env.get("PYTHONPATH")
        env["PYTHONPATH"] = str(src) if not existing else f"{src}{os.pathsep}{existing}"

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=root,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != 0:
        return {"pytest --collect-only": result.stdout.strip()}, {}
    return {}, {}


def main():
    parser = argparse.ArgumentParser(description="Validate a generated QA automation project.")
    parser.add_argument("path")
    parser.add_argument("--collect", action="store_true", help="Run pytest --collect-only")
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    errors = {}
    skipped = {}
    if not root.exists():
        errors[str(root)] = "path does not exist"
    elif not root.is_dir():
        errors[str(root)] = "path is not a directory"
    else:
        errors.update(validate_pyproject(root))
        errors.update(validate_python(root))
        if args.collect and not errors:
            collect_errors, collect_skipped = run_collect(root)
            errors.update(collect_errors)
            skipped.update(collect_skipped)

    if errors:
        status = "fail"
    elif skipped:
        status = "partial"
    else:
        status = "pass"

    output = {
        "ok": status == "pass",
        "status": status,
        "errors": errors,
        "skipped": skipped,
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    raise SystemExit(0 if status == "pass" else 1)


if __name__ == "__main__":
    main()
