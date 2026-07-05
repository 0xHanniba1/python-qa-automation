# Flaky Diagnosis

Use this reference for intermittent failures, timing symptoms, retries, waits, polling, dynamic UI, parallel runs, or "sometimes passes".

## Evidence First

Before changing code, collect:

- Exact failing command and test node id.
- Failure rate if known, such as 1/10 or only in CI.
- Traceback, assertion diff, final URL, screenshot, trace/video for UI.
- Request/response, timeout, status code, and body shape for API.
- Environment differences: local vs CI, browser, base URL, worker count, test order, seed data.

Do not diagnose a flaky test from the last stack trace alone. The fix must explain why the same test sometimes passes.

## Classification

Pick one primary cause:

| Cause | Signal | Preferred fix |
|---|---|---|
| Missing wait | State changes after action, assertion runs too early | Web-first assertion or request polling |
| Brittle locator | Selector matches wrong/hidden/changing element | Role/label/text/test id locator |
| Animation/rendering | Element exists but is not actionable yet | Assert final visible/enabled state |
| Network/eventual consistency | Backend state arrives later | Poll read endpoint with timeout |
| Data pollution | Record already exists, shared account changed | Unique data and cleanup |
| Parallel interference | Fails only with multiple workers | Per-worker data isolation |
| Environment issue | Service/browser/config missing | Fix setup, skip with reason if optional |
| Product bug | App violates expected behavior | Report product bug, do not loosen test |

## Repair Rules

- Do not add `time.sleep`.
- Do not increase global timeout before proving the boundary that needs more time.
- Do not add broad retries to hide an unknown cause.
- Prefer Playwright `expect` assertions over manual polling for UI state.
- Prefer API/request polling for backend eventual consistency.
- Keep assertions specific. Replacing a meaningful assertion with "element exists" is not a fix.
- If a retry is necessary for a known external transient, scope it to that operation and state why.

## Verification

After repair:

1. Re-run the narrow failing test.
2. Re-run it in a short loop when practical, for example 5-10 times.
3. Re-run with the same worker count or CI-like setting that exposed the flake.
4. Report whether evidence covers local only, CI only, or both.

If the failure cannot be reproduced, return the missing artifact or next probe instead of editing selectors or waits speculatively.
