# Common Rules

Apply these rules in both API and UI modes.

## Project Contract

- Generate a project that can run with Python 3.11+.
- Prefer `pytest` and standard Python tooling over custom runners.
- Put environment-specific values in `.env.example`; never create `.env`.
- Refuse to hardcode real hosts, tokens, cookies, usernames, passwords, or production-only data.
- Keep the first scaffold small enough to collect with one command.
- Do not overwrite existing tests or fixtures during incremental work.
- Do not scaffold inside an existing project until `scripts/inspect_project.py` has been run and relevant files have been read.
- Treat scaffold output as a starting point, not the final deliverable.
- In UI mode, API calls may support setup, cleanup, or post-condition checks for the UI scenario. Do not expand that into broad API endpoint coverage unless the user switches to API mode.
- Any test that creates or mutates data needs an explicit isolation and cleanup plan. Read `test-data.md` before writing it.
- Any timing-sensitive or intermittent failure needs evidence before repair. Read `flaky-diagnosis.md` before adding waits, retries, or polling.

## Intake Checklist

Before writing code, identify:

- target mode: `api` or `ui`;
- work type: new project, existing project, API doc generation, UI flow automation, or failure analysis;
- source material: requirement text, API doc, page URL, screenshot, existing tests, logs, or trace artifacts;
- execution boundary: local fake service, staging, production-like, or unknown;
- required verification command and any missing dependency.
- data ownership and cleanup boundary for any mutating scenario.

## Validation Loop

1. Generate or edit files.
2. Run `python scripts/validate_generated.py <output-dir>` from this skill for Python/TOML/collect checks.
3. Fix syntax, TOML, missing-file, and collection errors.
4. If `--collect` returns `status: partial` or reports skipped dependencies, install the generated project before claiming collection is verified.
5. Run the generated or target project's own pytest command when dependencies are available.
6. For UI, verify Playwright browser setup before real execution.
7. Report exactly what passed, failed, skipped, and what was not run.

## Generated Project Defaults

- Use `pyproject.toml` for pytest configuration.
- Keep generated tests readable before adding abstractions.
- Put reusable setup in `tests/conftest.py`.
- Keep test data close to the tests unless a real second scenario requires a shared data layer.
- Add comments only for non-obvious trust boundaries or intentional simplifications.
- Prefer one useful smoke test over many generic tests that only assert status code or body visibility.
- UI smoke tests must assert a user-visible business signal, not merely that `body` is visible.
- Prefer unique, test-owned records over shared mutable fixtures. Shared accounts are allowed only when the test does not change account state.
