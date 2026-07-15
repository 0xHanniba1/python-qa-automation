# Common Rules

Apply these rules in both API and UI modes.

## Project Contract

- Complete one immediate delivery route per invocation; do not silently continue into another route.
- Read the target project's instructions, manifest, relevant tests, and `git status` before editing.
- Require a confirmed expected result before generating an automated assertion.
- Generate a project that can run with Python 3.11+.
- Prefer `pytest` and standard Python tooling over custom runners.
- Put environment-specific values in `.env.example`; never create `.env`.
- Refuse to hardcode real hosts, tokens, cookies, usernames, passwords, or production-only data.
- Keep the first scaffold small enough to collect with one command.
- Do not overwrite existing tests or fixtures during incremental work.
- Do not scaffold inside an existing project. Run the bundled project inspector and read relevant files before incremental work.
- Treat scaffold output as a starting point, not the final deliverable.
- In UI mode, API calls may support setup, cleanup, or post-condition checks for the UI scenario. Do not expand that into broad API endpoint coverage unless the user switches to API mode.
- Any test that creates or mutates data needs an explicit isolation and cleanup plan. Read `test-data.md` before writing it.
- Any timing-sensitive or intermittent failure needs evidence before repair. Read `flaky-diagnosis.md` before adding waits, retries, or polling.
- Read and update `TEST_PLAN.md` when the project already uses it or project instructions require it. Do not introduce it as a universal convention.

## Intake Checklist

Before writing code, identify:

- delivery route: `test-design`, `new-project`, `existing-project`, `delivery-integration`, or `failure-analysis`;
- target mode when required: `api` or `ui`;
- immediate deliverable and explicit non-scope;
- source material: requirement text, API doc, page URL, screenshot, existing tests, logs, or trace artifacts;
- requirement authority and expected result used as the test oracle;
- execution boundary: local fake service, staging, production-like, or unknown;
- verification method, plus the required command and any missing dependency for code-producing routes;
- data ownership and cleanup boundary for any mutating scenario;
- project assets that must stay synchronized, such as `TEST_PLAN.md`.

## Validation Loop

For code-producing routes:

1. Generate or edit only the files required by the selected route.
2. For `new-project`, run `<python> "<skill-dir>/scripts/validate_generated.py" "<project-dir>" --mode "<mode>"` with `api` or `ui` as the selected mode. For `existing-project`, omit `--mode` and treat the validator as a generic Python/config check only. Use the Python 3.11+ command resolved during preflight.
3. Fix syntax, TOML, missing-file, and collection errors.
4. If `--collect` returns `status: partial` or reports skipped dependencies, install the generated project before claiming collection is verified.
5. Run the target project's own narrow test and relevant regression command when dependencies are available.
6. For UI, verify Playwright browser setup before real execution.
7. Update test-plan status only after verification succeeds.
8. Report exactly what passed, failed, skipped, and what was not run.

## Generated Project Defaults

- Use `pyproject.toml` for pytest configuration.
- Keep generated tests readable before adding abstractions.
- Put reusable setup in `tests/conftest.py`.
- Keep test data close to the tests unless a real second scenario requires a shared data layer.
- Add comments only for non-obvious trust boundaries or intentional simplifications.
- Prefer one useful smoke test over many generic tests that only assert status code or body visibility.
- UI smoke tests must assert a user-visible business signal, not merely that `body` is visible.
- Prefer unique, test-owned records over shared mutable fixtures. Shared accounts are allowed only when the test does not change account state.
