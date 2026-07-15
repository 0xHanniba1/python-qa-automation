# UI Mode

Use UI mode for browser-driven automation.

## Baseline

- Generate `pytest + pytest-playwright`.
- Put Page Objects in `pages/`.
- Put tests in `tests/e2e/`.
- Use `WEB_BASE_URL` from the environment.
- Use `WEB_SMOKE_TEXT` for the first scaffold's required visible business signal.
- Configure Playwright failure artifacts through pytest options:
  - `--tracing retain-on-failure`
  - `--video retain-on-failure`
  - `--screenshot only-on-failure`
- For existing projects, preserve their current Page Object, fixture, and test naming conventions.
- For mobile web, visual regression, multi-tab/window, download, upload, dialog, iframe, or complex browser-state scenarios, read `advanced-ui.md` before code. For native/hybrid Appium requests, use that reference only to produce advisory scope and a handoff.

## UI Flow Triage

Before code, turn the user's page flow into:

| Step | Action | Locator strategy | Assertion | Test data | Artifact/evidence |
|---|---|---|---|---|---|

If a screenshot is provided, identify visible labels, roles, stable text, form fields, and expected state changes. If a URL is provided, inspect existing app/test code first when available; otherwise keep selectors conservative and user-facing.

If the flow needs accounts, seeded records, uploads, cleanup, or API setup/teardown, read `test-data.md` before writing fixtures.

If the flow depends on device size, browser context, tabs, files, downloads, dialogs, iframe content, or visual baselines, add those details to the matrix before code.

## Locator Rules

Prefer locators in this order:

1. `get_by_role`
2. `get_by_label`
3. `get_by_placeholder`
4. `get_by_text`
5. `get_by_test_id`
6. short CSS only when the page has no stable user-facing contract

Use Playwright auto-waiting and assertions. Do not add `time.sleep` for UI stability.

When no stable locator exists, add a note recommending `data-testid` or an accessible label instead of locking in a brittle selector.

If a locator or assertion is flaky, read `flaky-diagnosis.md` before changing waits, timeouts, retries, or selector strategy.

## Test Design

- Start with one smoke test that loads the target page and asserts a stable business signal.
- Generate a smoke test only after a stable visible business signal is confirmed. If none is known, stop at test design and request the missing oracle instead of generating a skipped placeholder or asserting `body` visibility.
- Add Page Object methods only for repeated actions or named business steps.
- Keep assertions in tests unless the assertion is a reusable page invariant.
- API calls are allowed for setup, teardown, or server-side post-condition checks tied to the UI scenario. Do not generate broad endpoint coverage in UI mode.
- For login flows, keep credentials in environment variables and skip when missing.
- For flows that mutate data, create test-owned records and clean them up through UI or API. Do not depend on shared record names.
- For forms, cover one valid submit and one meaningful validation error before broad permutations.
- For navigation, assert URL or page state after the click, not just that the click succeeded.
- For dynamic pages, assert visible state with Playwright `expect`, not sleeps.
- For visual assertions, use stable baselines and mask or avoid volatile regions such as timestamps, avatars, ads, animations, and random data.

## Generated Files

Expected baseline files:

- `pyproject.toml`
- `.env.example`
- `pages/home_page.py`
- `tests/conftest.py`
- `tests/e2e/test_smoke.py`

## Do Not

- Do not use brittle full DOM CSS paths.
- Do not depend on headed mode for normal execution.
- Do not add Allure or custom HTML reports unless requested.
- Do not store screenshots or videos outside the generated test artifact directories unless requested.
- Do not claim a UI flow is verified unless the target browser test actually ran or the limitation is stated.
- Do not force mobile, visual regression, or file-transfer flows into the simple web scaffold without the required tooling and environment assumptions.
- Do not implement native/hybrid Appium automation in this skill; return advisory requirements and a handoff instead.
