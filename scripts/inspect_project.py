#!/usr/bin/env python3
"""Inspect a Python QA automation project and summarize likely entry points."""

import argparse
import fnmatch
import json
import os
from pathlib import Path


MANIFESTS = [
    "pyproject.toml",
    "pytest.ini",
    "tox.ini",
    "setup.cfg",
    "setup.py",
    "requirements.txt",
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


def detect_frameworks(root, files):
    text = "\n".join(read_text(root / file) for file in files[:40])
    frameworks = []
    if "pytest" in text or (root / "pytest.ini").exists():
        frameworks.append("pytest")
    if "pytest-playwright" in text or "playwright" in text:
        frameworks.append("playwright")
    if "requests" in text:
        frameworks.append("requests")
    if "httpx" in text:
        frameworks.append("httpx")
    return frameworks


def likely_commands(root, frameworks):
    commands = []
    if "pytest" in frameworks or any((root / name).exists() for name in ["pyproject.toml", "pytest.ini"]):
        commands.append("python -m pytest --collect-only")
        commands.append("python -m pytest")
    if "playwright" in frameworks:
        commands.insert(0, "python -m playwright install chromium")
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
    config_files = existing(root, MANIFESTS)
    instruction_files = existing(root, INSTRUCTIONS)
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
        "likely_commands": likely_commands(root, frameworks),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
