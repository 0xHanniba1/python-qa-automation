# Existing Project Workflow

Use this when the user points at an existing repository, test suite, or module.

## Inspect First

Run:

```bash
python scripts/inspect_project.py <project-dir>
```

Then read the files it reports before editing:

- `AGENTS.md`, `CLAUDE.md`, or local project instructions when present.
- `pyproject.toml`, `pytest.ini`, `tox.ini`, or setup files.
- Existing `tests/`, `pages/`, `conftest.py`, API clients, fixtures, and helpers.

## Integration Rules

- Preserve the project's existing structure; do not scaffold over it.
- Add the smallest test file, fixture, Page Object method, or API client method that fits the current conventions.
- Prefer extending existing fixtures and clients over creating parallel helpers.
- Do not rename, move, or delete existing tests unless the user explicitly asks.
- For incremental API tests, keep endpoint-specific files near existing API tests.
- For incremental UI tests, follow existing Page Object and locator conventions.

## Output

Before editing, state:

- detected framework and commands;
- target files to change;
- what will not be touched.

After editing, run the project's own verification command. If no command is discoverable, run `scripts/validate_generated.py <project-dir>` and report that full verification is unavailable.
