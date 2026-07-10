# Test Design

Use this reference when the input is a requirement, user story, bug ticket, release note, regression scope, screenshot, or vague testing request.

## Intake

Extract before code:

- requirement source and the person or artifact authorized to define expected behavior;
- feature intent and user value;
- changed behavior and unchanged behavior;
- affected roles, tenants, permissions, platforms, browsers, and environments;
- inputs, outputs, states, events, and integrations;
- explicit acceptance criteria and implicit business rules;
- known risks, production incidents, and areas touched by recent code changes.

If sources conflict, identify the conflict and stop before automation until the expected behavior is resolved. If the expected result is missing, ask for it or mark the scenario as exploratory/manual instead of inventing assertions.

## Test Point Matrix

Produce this compact matrix before automation. Put a shared requirement or ticket link above the table; add row-level source notes only when scenarios come from different authorities.

| Area | Scenario | Priority | Expected result | Layer | Data | Automate? |
|---|---|---|---|---|---|---|

Priority:

- `P0`: release blocker, money/security/data loss/core journey.
- `P1`: important functional regression or high-traffic path.
- `P2`: edge case, compatibility, low-frequency path.

Layer:

- `API`: business rule, data state, auth, validation, contract, idempotency, integration.
- `UI`: critical user journey, layout-dependent behavior, client validation, browser behavior.
- `Unit/component`: isolated logic or component behavior that does not need service or browser integration.
- `Manual exploratory`: usability, ambiguous expectation, one-off investigation.
- `Not automated`: low value, too volatile, no stable oracle, or covered better elsewhere.

## Coverage Heuristics

Include only relevant groups:

- smoke path;
- happy path and primary variants;
- negative validation;
- boundary values;
- permission and ownership;
- state transition;
- cross-field rules;
- integration with downstream/upstream systems;
- data consistency after create/update/delete;
- compatibility across browser/device only when user-facing risk exists;
- regression cases from bugs or production incidents.

## Bug Ticket Flow

For a bug ticket:

1. Restate the observed behavior and expected behavior.
2. Identify the smallest regression test that fails before the fix.
3. Place the test at the lowest reliable layer.
4. Keep the assertion tied to the bug's root cause, not the incidental symptom.
5. Add UI coverage only when the bug is browser/user-flow specific.

## Automation Decision

Prefer API automation when the UI does not add confidence. Prefer UI automation for critical user journeys and client-side behavior. Avoid automating cases that need human judgment, unstable data, or frequent manual interpretation.

## Handoff

- For the `test-design` route, stop after the reviewed matrix and automation recommendation; do not create test code.
- For a code-producing route, treat the approved matrix as input and implement only the selected rows.
- If the project uses `TEST_PLAN.md`, map approved rows into its coverage matrix as `Planned`. Move a row to `In Progress` only when implementation begins and to `Automated` only after verification passes.
- Record unresolved expectations as manual/exploratory or deferred instead of hiding them in implementation notes.
