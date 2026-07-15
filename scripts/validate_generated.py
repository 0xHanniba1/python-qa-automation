#!/usr/bin/env python3
"""Validate generated or existing Python QA automation projects."""

import argparse
import ast
import importlib.metadata
import json
import math
import os
import re
import subprocess
import sys
import tokenize
import tomllib
from pathlib import Path

try:
    from packaging.requirements import InvalidRequirement, Requirement
except ImportError:  # Keep structural validation usable with the standard library only.
    InvalidRequirement = ValueError
    Requirement = None


SKIP_DIRS = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}
PROJECT_CONFIGS = {
    "pyproject.toml",
    "pytest.ini",
    "requirements.txt",
    "setup.cfg",
    "setup.py",
    "tox.ini",
}
REQUIREMENT_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
MAX_COLLECT_OUTPUT = 20_000


def is_ignored(path, root):
    return any(part in SKIP_DIRS for part in path.relative_to(root).parts)


def python_files(root):
    return [
        path
        for path in sorted(root.rglob("*.py"))
        if not is_ignored(path, root)
    ]


def test_files(root):
    found = set()
    for pattern in ("test_*.py", "*_test.py"):
        found.update(
            path
            for path in root.rglob(pattern)
            if not is_ignored(path, root)
        )
    return sorted(found)


def test_file_has_tests(path):
    """Return whether a test module declares or imports a collectable test."""
    try:
        with tokenize.open(str(path)) as source_file:
            source = source_file.read()
        tree = ast.parse(source, filename=str(path))
    except (OSError, UnicodeError, SyntaxError):
        # The syntax/readability validator reports these errors separately.
        return True

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("test_"):
                return True
        elif isinstance(node, ast.ClassDef):
            is_test_class = node.name.startswith("Test") or any(
                (isinstance(base, ast.Name) and base.id == "TestCase")
                or (isinstance(base, ast.Attribute) and base.attr == "TestCase")
                for base in node.bases
            )
            if is_test_class and any(
                isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef))
                and member.name.startswith("test_")
                for member in node.body
            ):
                return True
        elif isinstance(node, ast.ImportFrom) and any(
            alias.name == "*" or alias.name.startswith("test_")
            for alias in node.names
        ):
            return True
    return False


def validate_python(root):
    errors = {}
    for path in python_files(root):
        try:
            with tokenize.open(str(path)) as source_file:
                source = source_file.read()
            ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            errors[str(path)] = f"syntax error: {exc}"
        except (OSError, UnicodeError) as exc:
            errors[str(path)] = f"could not read Python source: {exc}"
    return errors


def validate_project_config(root):
    errors = {}
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        try:
            tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            errors["pyproject.toml"] = f"TOML error: {exc}"
        return errors

    has_config = any((root / name).exists() for name in PROJECT_CONFIGS)
    has_requirements = any(root.glob("requirements*.txt"))
    if not has_config and not has_requirements:
        errors["project config"] = "missing Python project or test configuration"
    return errors


def validate_structure(root, mode=None):
    errors = {}
    found_tests = test_files(root)
    if not found_tests:
        errors["tests"] = "missing pytest test files"
    elif not any(test_file_has_tests(path) for path in found_tests):
        errors["tests"] = "pytest test files contain no collectable tests"

    if mode is None:
        return errors

    required = ["pyproject.toml", ".env.example", "tests/conftest.py"]
    for relative in required:
        if not (root / relative).is_file():
            errors[relative] = f"missing required {mode} scaffold file"

    if mode == "api":
        if not list(root.glob("src/*/api_client.py")):
            errors["src/<package>/api_client.py"] = "missing API client"
        api_tests = list((root / "tests" / "api").glob("test_*.py"))
        if not api_tests or not any(test_file_has_tests(path) for path in api_tests):
            errors["tests/api/test_*.py"] = "missing API tests"
    elif mode == "ui":
        if not (root / "pages" / "home_page.py").is_file():
            errors["pages/home_page.py"] = "missing UI page object"
        ui_tests = list((root / "tests" / "e2e").glob("test_*.py"))
        if not ui_tests or not any(test_file_has_tests(path) for path in ui_tests):
            errors["tests/e2e/test_*.py"] = "missing UI tests"
    return errors


def project_dependencies(root):
    path = root / "pyproject.toml"
    if not path.exists():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        return []
    dependencies = data.get("project", {}).get("dependencies", [])
    return dependencies if isinstance(dependencies, list) else []


def requirement_issue(requirement):
    if not isinstance(requirement, str) or not requirement.strip():
        return "invalid empty project dependency"

    if Requirement is not None:
        try:
            parsed = Requirement(requirement)
        except InvalidRequirement:
            return f"invalid requirement: {requirement}"
        if parsed.marker is not None and not parsed.marker.evaluate():
            return None

        try:
            installed = importlib.metadata.version(parsed.name)
        except importlib.metadata.PackageNotFoundError:
            return str(parsed)

        if parsed.url:
            return f"{parsed.name} direct URL requirement is not verifiable"
        if parsed.specifier and not parsed.specifier.contains(
            installed,
            prereleases=True,
        ):
            return f"{parsed.name}{parsed.specifier} (installed {installed})"
        return None

    match = REQUIREMENT_NAME.match(requirement)
    if not match:
        return f"invalid requirement: {requirement}"
    name = match.group(1)
    try:
        importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return name

    remainder = requirement[match.end():].strip()
    if remainder:
        return f"{name} requirement is unverified (install packaging)"
    return None


def missing_dependencies(root):
    issues = []
    seen = set()
    requirements = ["pytest", *project_dependencies(root)]
    for requirement in requirements:
        issue = requirement_issue(requirement)
        if issue and issue not in seen:
            issues.append(issue)
            seen.add(issue)
    return sorted(issues, key=str.lower)


def truncate_output(value):
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    value = (value or "").strip()
    if len(value) <= MAX_COLLECT_OUTPUT:
        return value
    return value[:MAX_COLLECT_OUTPUT] + "\n... output truncated"


def run_collect(root, timeout=60.0):
    dependency_issues = missing_dependencies(root)
    if dependency_issues:
        return {}, {
            "pytest --collect-only": (
                "skipped: unavailable or unverified project dependencies: "
                + ", ".join(dependency_issues)
            )
        }

    env = os.environ.copy()
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTHONPATH", None)
    src = root / "src"
    if src.exists():
        env["PYTHONPATH"] = str(src)

    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q"],
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        detail = truncate_output(exc.stdout)
        message = f"timed out after {timeout:g}s"
        if detail:
            message += f"\n{detail}"
        return {"pytest --collect-only": message}, {}

    if result.returncode != 0:
        return {"pytest --collect-only": truncate_output(result.stdout)}, {}
    return {}, {}


def main():
    parser = argparse.ArgumentParser(description="Validate a Python QA automation project.")
    parser.add_argument("path")
    parser.add_argument(
        "--mode",
        choices=["api", "ui"],
        help="Validate the required files for a generated API or UI scaffold",
    )
    parser.add_argument("--collect", action="store_true", help="Run pytest --collect-only")
    parser.add_argument(
        "--collect-timeout",
        type=float,
        default=60.0,
        help="Collection timeout in seconds (default: 60)",
    )
    args = parser.parse_args()
    if not math.isfinite(args.collect_timeout) or args.collect_timeout <= 0:
        parser.error("--collect-timeout must be finite and greater than zero")

    root = Path(args.path).expanduser().resolve()
    errors = {}
    skipped = {}
    if not root.exists():
        errors[str(root)] = "path does not exist"
    elif not root.is_dir():
        errors[str(root)] = "path is not a directory"
    else:
        errors.update(validate_project_config(root))
        errors.update(validate_python(root))
        errors.update(validate_structure(root, args.mode))
        if args.collect and not errors:
            collect_errors, collect_skipped = run_collect(root, args.collect_timeout)
            errors.update(collect_errors)
            skipped.update(collect_skipped)

    if errors:
        status = "fail"
    elif skipped:
        status = "partial"
    else:
        status = "pass"

    output = {
        "errors": errors,
        "mode": args.mode or "generic",
        "ok": status == "pass",
        "skipped": skipped,
        "status": status,
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    raise SystemExit(0 if status == "pass" else 1)


if __name__ == "__main__":
    main()
