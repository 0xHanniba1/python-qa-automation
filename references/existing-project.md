# Existing Project Workflow

Use this when the user points at an existing repository, test suite, or module.

## Inspect First

Resolve `<skill-dir>` to the directory containing the active skill, then run:

```bash
git -C "<project-dir>" status --short --branch -uall
<python> "<skill-dir>/scripts/inspect_project.py" "<project-dir>"
```

Then read the files it reports before editing:

- `AGENTS.md`, `CLAUDE.md`, or local project instructions when present.
- `pyproject.toml`, `pytest.ini`, `tox.ini`, or setup files.
- Existing `tests/`, `pages/`, `conftest.py`, API clients, fixtures, and helpers.
- `TEST_PLAN.md` when present or required by project instructions.

Preserve unrelated and pre-existing worktree changes. If a target file already has changes, read and work with them instead of replacing them.

## Integration Rules

- Preserve the project's existing structure; do not scaffold over it.
- Add the smallest test file, fixture, Page Object method, or API client method that fits the current conventions.
- Prefer extending existing fixtures and clients over creating parallel helpers.
- Do not rename, move, or delete existing tests unless the user explicitly asks.
- For incremental API tests, keep endpoint-specific files near existing API tests.
- For incremental UI tests, follow existing Page Object and locator conventions.
- Set an existing test-plan scenario to `In Progress` before implementation and `Automated` only after verification succeeds.
- Do not create `TEST_PLAN.md` unless project instructions or the user require it.

## Output

Before editing, state:

- detected framework and commands;
- target files to change;
- what will not be touched.

After editing, run the project's own verification command. If no command is discoverable, run the bundled validator below and report that full verification is unavailable.

Use the bundled validator with its resolved path:

```bash
<python> "<skill-dir>/scripts/validate_generated.py" "<project-dir>"
```

Report the exact command and result. A validator pass without the project's own tests is partial evidence, not full verification.
