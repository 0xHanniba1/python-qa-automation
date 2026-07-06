# Delivery Integrations

Use this reference when the user asks for CI, Jenkins, GitHub Actions, Allure, pytest reports, release gates, scheduled regression, or performance smoke checks.

## Intake

Before editing, identify:

- target platform: local script, Jenkins, GitHub Actions, GitLab CI, or other CI;
- test suite to run: smoke, API, UI, regression, flaky reproduction, or performance smoke;
- required environment variables and secret names;
- browser/dependency setup;
- artifact retention: junit xml, html, Allure results, screenshots, videos, traces, logs;
- pass/fail gate and allowed skips.

Do not create or modify production credentials. Do not invent secret names if the repo already has conventions.

## CI Rules

- Prefer the project's existing test command and dependency manager.
- Add the smallest stage/job that proves value.
- Cache dependencies only when the project already uses caching or the setup cost is material.
- Upload failure artifacts for UI tests: traces, screenshots, videos, and pytest output.
- Keep destructive tests behind an explicit non-production environment signal.
- Do not use `--maxfail`, retries, or broad skip markers to hide failures unless the user asks for a diagnostic run.

## Jenkins

When adding Jenkins support:

- inspect existing `Jenkinsfile` or shared library conventions first;
- add a dedicated stage for the requested suite;
- keep credentials in Jenkins credentials binding or environment injection;
- archive junit and UI artifacts;
- avoid changing deployment or production stages unless explicitly requested.

## Allure And Reports

- Add Allure only when requested.
- Keep report generation separate from test correctness.
- Do not require Allure for local collection or smoke execution.
- Ensure raw pytest output or junit remains available for CI triage.

## Performance Smoke

Use this only for lightweight checks, not full performance engineering:

| Scenario | Metric | Threshold | Load shape | Environment | Tool |
|---|---|---|---|---|---|

Rules:

- Define threshold and environment before code.
- Use API-level checks for latency and availability unless browser performance is the explicit target.
- Keep load low by default and avoid production unless explicitly approved.
- Report confidence limits and what the smoke does not prove.

## Validation

Run local syntax/config checks when possible. If CI cannot be executed locally, report the exact command or pipeline step that remains unverified.
