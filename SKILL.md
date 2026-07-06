---
name: python-qa-automation
description: Plan, design, scaffold, extend, and repair QA automation workflows centered on Python pytest for API testing and web UI testing, with guidance for mobile/Appium, visual regression, CI/Jenkins, Allure/reporting, and performance checks when explicitly requested. Use when the user wants to turn requirements, user stories, bug tickets, Swagger/OpenAPI/Postman/Markdown API docs, page flows, screenshots, existing test projects, pytest failures, Playwright traces, test data setup/cleanup needs, flaky symptoms, contract/schema validation needs, or release-regression scope into maintainable test design and automation. Handles test analysis, coverage matrices, API contract and schema checks, existing-project integration, Playwright Page Object flows, advanced UI scenarios, validation, failure triage, data isolation, flaky diagnosis, and delivery integration. Do not build hybrid API+UI flows unless the user explicitly chooses one mode first.
---

# Python QA Automation

## Overview

Drive QA automation work from intake to verification. Scaffolding is only one tool; first decide whether the task is test analysis, a new project, an existing project change, API-document generation, UI-flow automation, delivery integration, or failure analysis.

Keep API and UI modes separate. If the request mixes both, ask the user to choose `api` or `ui` before generating code. In UI mode, API calls are allowed only as supporting setup, teardown, or server-side post-condition checks; do not turn them into a parallel API suite.

## Intake Router

Always read `references/common-rules.md`, then choose exactly one route:

- **New project**: read the selected mode guide, then use `scripts/scaffold.py`.
- **Existing project**: read `references/existing-project.md`; inspect the repo before adding files.
- **Requirement, user story, bug ticket, or regression scope**: read `references/test-design.md`; produce test points before code.
- **API document or endpoint list**: read `references/api-mode.md`; prefer a specialized API generation workflow when available.
- **UI flow, screenshot, or browser task**: read `references/ui-mode.md`.
- **CI, Jenkins, Allure/reporting, performance, or release-gate request**: read `references/delivery-integrations.md`.
- **Failed pytest or Playwright run**: read `references/failure-analysis.md`.

If more than one route applies, pick the route that matches the user's immediate deliverable. Ask only when choosing wrongly would overwrite work, run real systems, or mix API and UI modes.

Read `references/test-data.md` whenever a task creates, mutates, deletes, logs in, uploads, checks server-side state, or needs setup/cleanup data. Read `references/flaky-diagnosis.md` whenever a task mentions intermittent failure, timing, retries, waits, dynamic UI, polling, parallel execution, or "sometimes passes". Read `references/api-contracts.md` whenever a task mentions OpenAPI/Swagger schema validation, contract testing, response schema, enum, nullable, backward compatibility, permissions, roles, or error-code coverage. Read `references/advanced-ui.md` whenever a task mentions Appium, mobile browser/device, visual regression, screenshots as baselines, multi-tab/window, downloads, uploads, dialogs, iframes, or complex browser state.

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
4. For schema, contract, permission, compatibility, or error-code coverage, read `references/api-contracts.md` and add the required matrix columns before code.
5. If scenarios create or mutate data, read `references/test-data.md` and add setup/cleanup to the matrix before code.
6. For a new project, run `scripts/scaffold.py --mode api`.
7. For an existing project, preserve its layout and add the smallest compatible tests.
8. Keep secrets and hosts in environment variables: `API_BASE_URL`, `API_TOKEN`.
9. Validate with `scripts/validate_generated.py <output-dir>` and the project's pytest command.

## UI Workflow

1. Read `references/ui-mode.md`.
2. Convert the user flow into steps, stable locators, assertions, setup data, and failure artifacts.
3. If the flow needs accounts, seed records, uploads, or cleanup, read `references/test-data.md`.
4. If the flow includes mobile/Appium, visual regression, multi-tab/window, downloads, uploads, dialogs, iframes, or complex browser state, read `references/advanced-ui.md`.
5. If the page is dynamic or the request mentions flaky behavior, read `references/flaky-diagnosis.md`.
6. For a new project, run `scripts/scaffold.py --mode ui`.
7. For an existing project, follow its current Page Object, fixture, and test naming conventions.
8. Prefer user-facing locators: role, label, text, placeholder, test id. Avoid sleeps and brittle CSS chains.
9. Keep the target host in `WEB_BASE_URL`; do not hardcode production URLs.
10. Validate with `scripts/validate_generated.py <output-dir>`, then run Playwright setup and pytest.

## Test Design Workflow

1. Read `references/test-design.md`.
2. Extract feature intent, changed behavior, affected roles, inputs, outputs, states, and risks.
3. Produce test points grouped by smoke, functional, negative, boundary, permission, integration, regression, and automation candidate.
4. Mark priority and automation layer: API, UI, unit/component, manual exploratory, or not worth automating.
5. Only generate automation after the scope and expected results are clear.

## Delivery Integration Workflow

1. Read `references/delivery-integrations.md`.
2. Identify the target: CI command, Jenkinsfile/stage, Allure/reporting, release gate, or performance smoke.
3. Add the smallest integration compatible with the existing project.
4. Keep secrets in the CI secret store or environment variables; do not commit credentials.
5. Validate locally when possible and state any CI-only assumptions.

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
- Do not add CI, Jenkins, Allure, Appium, desktop automation, visual regression, or performance testing by default; add them only when explicitly requested and scoped.
- Do not create `.env`, store credentials, call production systems, or invent real tokens.
- Do not add an LLM API dependency inside the generated test project. The host agent performs reasoning and repair.
