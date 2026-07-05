---
name: python-qa-automation
description: Plan, scaffold, extend, and repair Python pytest automation workflows for API testing and web UI testing. Use when the user wants to turn requirements, Swagger/OpenAPI/Postman/Markdown API docs, page flows, screenshots, existing test projects, pytest failures, Playwright traces, test data setup/cleanup needs, or flaky test symptoms into maintainable Python automation. Handles new-project scaffolding, existing-project integration, API test design, Playwright Page Object flows, validation, failure triage, data isolation, and flaky diagnosis. Do not build hybrid API+UI flows unless the user explicitly chooses one mode first.
---

# Python QA Automation

## Overview

Drive Python QA automation work from intake to verification. Scaffolding is only one tool; first decide whether the task is a new project, an existing project change, API-document generation, UI-flow automation, or failure analysis.

Keep API and UI modes separate. If the request mixes both, ask the user to choose `api` or `ui` before generating code. In UI mode, API calls are allowed only as supporting setup, teardown, or server-side post-condition checks; do not turn them into a parallel API suite.

## Intake Router

Always read `references/common-rules.md`, then choose exactly one route:

- **New project**: read the selected mode guide, then use `scripts/scaffold.py`.
- **Existing project**: read `references/existing-project.md`; inspect the repo before adding files.
- **API document or endpoint list**: read `references/api-mode.md`; prefer a specialized API generation workflow when available.
- **UI flow, screenshot, or browser task**: read `references/ui-mode.md`.
- **Failed pytest or Playwright run**: read `references/failure-analysis.md`.

If more than one route applies, pick the route that matches the user's immediate deliverable. Ask only when choosing wrongly would overwrite work, run real systems, or mix API and UI modes.

Read `references/test-data.md` whenever a task creates, mutates, deletes, logs in, uploads, checks server-side state, or needs setup/cleanup data. Read `references/flaky-diagnosis.md` whenever a task mentions intermittent failure, timing, retries, waits, dynamic UI, polling, parallel execution, or "sometimes passes".

## Project Inspection

For existing projects, run:

```bash
python scripts/inspect_project.py <project-dir>
```

Use the JSON summary to find manifests, test directories, pytest configuration, Playwright usage, and likely commands. Then read the relevant files yourself before editing.

## Scaffold Tool

Generate the baseline project with:

```bash
python scripts/scaffold.py --mode api --out <output-dir> --project-name <name>
python scripts/scaffold.py --mode ui --out <output-dir> --project-name <name>
```

The scaffold refuses to overwrite existing files unless `--force` is passed. Do not use `--force` unless the user explicitly asks to replace generated files.

## API Workflow

1. Read `references/api-mode.md`.
2. Classify the input: API doc, endpoint list, existing tests, bug fix, or new scaffold.
3. For API docs, produce a coverage matrix before code: happy path, validation, auth, pagination, idempotency, upload, and documented errors.
4. If scenarios create or mutate data, read `references/test-data.md` and add setup/cleanup to the matrix before code.
5. For a new project, run `scripts/scaffold.py --mode api`.
6. For an existing project, preserve its layout and add the smallest compatible tests.
7. Keep secrets and hosts in environment variables: `API_BASE_URL`, `API_TOKEN`.
8. Validate with `scripts/validate_generated.py <output-dir>` and the project's pytest command.

## UI Workflow

1. Read `references/ui-mode.md`.
2. Convert the user flow into steps, stable locators, assertions, setup data, and failure artifacts.
3. If the flow needs accounts, seed records, uploads, or cleanup, read `references/test-data.md`.
4. If the page is dynamic or the request mentions flaky behavior, read `references/flaky-diagnosis.md`.
5. For a new project, run `scripts/scaffold.py --mode ui`.
6. For an existing project, follow its current Page Object, fixture, and test naming conventions.
7. Prefer user-facing locators: role, label, text, placeholder, test id. Avoid sleeps and brittle CSS chains.
8. Keep the target host in `WEB_BASE_URL`; do not hardcode production URLs.
9. Validate with `scripts/validate_generated.py <output-dir>`, then run Playwright setup and pytest.

## Failure Workflow

1. Read `references/failure-analysis.md`.
2. Collect the command, failing test, traceback, assertion diff, network/log snippets, and Playwright trace/screenshot/video paths.
3. Classify the failure as product bug, test bug, environment issue, flaky timing, data/setup issue, or unclear.
4. For flaky timing, read `references/flaky-diagnosis.md`; for data/setup issues, read `references/test-data.md`.
5. Fix only when the root cause is supported by evidence; otherwise report the missing artifact or next probe.

## Validation

Run the lightweight validator after edits:

```bash
python scripts/validate_generated.py <output-dir>
```

If dependencies are installed, also run:

```bash
python scripts/validate_generated.py <output-dir> --collect
```

If `--collect` returns `status: partial` or reports a skipped dependency, install the generated project's dependencies before treating collection as verified:

```bash
python -m pip install -e <output-dir>
```

For UI projects, install browsers before real execution:

```bash
python -m playwright install chromium
```

## Non-Scope

- Do not build hybrid API+UI frameworks by default.
- In UI mode, do not add broad API endpoint coverage; API calls are only for setup, cleanup, or post-condition checks tied to the UI scenario.
- Do not add CI, Jenkins, Allure, Appium, desktop automation, or performance testing unless explicitly requested.
- Do not create `.env`, store credentials, call production systems, or invent real tokens.
- Do not add an LLM API dependency inside the generated test project. The host agent performs reasoning and repair.
