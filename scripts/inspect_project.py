#!/usr/bin/env python3
"""Inspect a Python QA automation project and summarize likely entry points."""

import argparse
import ast
import configparser
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tokenize
import tomllib
from pathlib import Path


MANIFESTS = [
    "pyproject.toml",
    "pytest.ini",
    "tox.ini",
    "setup.cfg",
    "setup.py",
    "requirements.txt",
    "Pipfile",
    "poetry.lock",
    "uv.lock",
]

INSTRUCTIONS = ["AGENTS.md", "CLAUDE.md", "README.md", "README.zh-CN.md"]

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
MAX_PYTHON_SCAN = 2_000


def rel(path, root):
    return str(path.relative_to(root))


def existing(root, names):
    return [name for name in names if (root / name).exists()]


def walk(root):
    for current, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in SKIP_DIRS]
        yield Path(current), dirs, files


def find_dirs(root, names):
    found = []
    wanted = set(names)
    for current, dirs, _files in walk(root):
        for name in dirs:
            if name in wanted:
                found.append(current / name)
    return sorted({rel(path, root) for path in found})


def find_files(root, patterns):
    found = []
    for current, _dirs, files in walk(root):
        for name in files:
            if any(fnmatch.fnmatch(name, pattern) for pattern in patterns):
                found.append(current / name)
    return sorted({rel(path, root) for path in found})


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def imported_modules(path):
    try:
        with tokenize.open(str(path)) as source_file:
            tree = ast.parse(source_file.read(), filename=str(path))
    except (OSError, UnicodeError, SyntaxError):
        return set()

    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".", 1)[0])
    return modules


def requirement_name(value):
    if not isinstance(value, str):
        return None

    value = value.strip()
    if not value or value.startswith(("#", "-")):
        return None
    value = value.split(" #", 1)[0].strip()

    match = re.fullmatch(
        r"([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]+\])?\s*(.*)",
        value,
    )
    if not match:
        return None
    name, suffix = match.groups()
    if suffix and suffix[0] not in "<>=!~;@":
        return None
    return re.sub(r"[-_.]+", "-", name).lower()


def pyproject_metadata(path):
    try:
        data = tomllib.loads(read_text(path))
    except tomllib.TOMLDecodeError:
        return set(), False

    project = data.get("project", {})
    dependencies = set()
    if isinstance(project, dict):
        declared = project.get("dependencies", [])
        if isinstance(declared, list):
            dependencies.update(filter(None, map(requirement_name, declared)))

        optional = project.get("optional-dependencies", {})
        if isinstance(optional, dict):
            for declared in optional.values():
                if isinstance(declared, list):
                    dependencies.update(filter(None, map(requirement_name, declared)))

    tool = data.get("tool", {})
    pytest_configured = isinstance(tool, dict) and isinstance(tool.get("pytest"), dict)
    return dependencies, pytest_configured


def requirements_dependencies(path):
    return {
        name
        for line in read_text(path).splitlines()
        if (name := requirement_name(line)) is not None
    }


def ini_metadata(path):
    parser = configparser.ConfigParser(interpolation=None)
    try:
        with path.open(encoding="utf-8") as source:
            parser.read_file(source)
    except (OSError, UnicodeError, configparser.Error):
        return set(), False

    dependencies = set()
    pytest_configured = False
    dependency_keys = {"deps", "install_requires", "tests_require"}
    for section in parser.sections():
        normalized_section = section.strip().lower()
        if normalized_section == "pytest" or normalized_section.startswith(
            "tool:pytest"
        ):
            pytest_configured = True
        for key, value in parser.items(section):
            if key.strip().lower() not in dependency_keys:
                continue
            for line in re.split(r"[\n,]", value):
                name = requirement_name(line)
                if name:
                    dependencies.add(name)
    return dependencies, pytest_configured


def detect_frameworks(root, files):
    config_files = [file for file in files if not file.endswith(".py")]
    python_paths = [root / file for file in files if file.endswith(".py")]
    dependencies = set()
    pytest_configured = (root / "pytest.ini").exists()
    for file in config_files:
        path = root / file
        if path.name == "pyproject.toml":
            declared, configured = pyproject_metadata(path)
            dependencies.update(declared)
            pytest_configured = pytest_configured or configured
        elif fnmatch.fnmatch(path.name, "requirements*.txt"):
            dependencies.update(requirements_dependencies(path))
        elif path.name in {"setup.cfg", "tox.ini"}:
            declared, configured = ini_metadata(path)
            dependencies.update(declared)
            pytest_configured = pytest_configured or configured

    imports = set()
    for path in python_paths[:MAX_PYTHON_SCAN]:
        imports.update(imported_modules(path))

    frameworks = []
    if (
        pytest_configured
        or "pytest" in imports
        or any(name == "pytest" or name.startswith("pytest-") for name in dependencies)
    ):
        frameworks.append("pytest")
    if dependencies.intersection({"playwright", "pytest-playwright"}) or "playwright" in imports:
        frameworks.append("playwright")
    if "requests" in dependencies or "requests" in imports:
        frameworks.append("requests")
    if "httpx" in dependencies or "httpx" in imports:
        frameworks.append("httpx")
    return frameworks


def python_command(root):
    candidates = [
        root / ".venv" / "bin" / "python",
        root / "venv" / "bin" / "python",
        root / ".venv" / "Scripts" / "python.exe",
        root / "venv" / "Scripts" / "python.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("python3") or shutil.which("python") or sys.executable


def likely_commands(root, frameworks):
    commands = []
    python = python_command(root)
    quoted_python = (
        subprocess.list2cmdline([python]) if os.name == "nt" else shlex.quote(python)
    )
    if "pytest" in frameworks:
        commands.append(f"{quoted_python} -m pytest --collect-only")
        commands.append(f"{quoted_python} -m pytest")
    if "playwright" in frameworks:
        commands.insert(0, f"{quoted_python} -m playwright install chromium")
    return commands


def main():
    parser = argparse.ArgumentParser(description="Inspect a Python QA automation project.")
    parser.add_argument("path")
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        print(json.dumps({"ok": False, "error": f"not a directory: {root}"}, indent=2))
        raise SystemExit(1)

    python_files = find_files(root, ["*.py"])
    config_files = sorted(
        set(existing(root, MANIFESTS))
        | {rel(path, root) for path in root.glob("requirements*.txt")}
    )
    instruction_files = sorted(
        set(existing(root, INSTRUCTIONS))
        | set(find_files(root, ["AGENTS.md", "CLAUDE.md"]))
    )
    test_dirs = find_dirs(root, ["tests", "test", "e2e"])
    page_dirs = find_dirs(root, ["pages", "page_objects"])
    conftest_files = find_files(root, ["conftest.py"])
    env_examples = find_files(root, [".env.example", "*.env.example"])
    frameworks = detect_frameworks(root, config_files + python_files)

    output = {
        "ok": True,
        "root": str(root),
        "instructions": instruction_files,
        "manifests": config_files,
        "frameworks": frameworks,
        "test_dirs": test_dirs,
        "page_dirs": page_dirs,
        "conftest_files": conftest_files,
        "env_examples": env_examples,
        "sample_python_files": python_files[:20],
        "python_files_scanned": min(len(python_files), MAX_PYTHON_SCAN),
        "python_scan_truncated": len(python_files) > MAX_PYTHON_SCAN,
        "likely_commands": likely_commands(root, frameworks),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
