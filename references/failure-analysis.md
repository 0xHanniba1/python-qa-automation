# Failure Analysis Workflow

Use this when the user provides pytest output, Playwright artifacts, screenshots, logs, trace files, or says a generated test failed.

## Evidence To Collect

- Exact command that failed.
- Failing test node id.
- Traceback and assertion diff.
- Environment variables that are safe to reveal, never secret values.
- For Playwright: screenshot, video, trace zip, console errors, request failures, and final URL.
- For API tests: request method/path, status code, response body shape, headers relevant to auth/content type, and timeout.

## Classify

Use one of these labels:

- **product bug**: app behavior violates documented or user-stated expectation.
- **test bug**: locator, assertion, fixture, or client code is wrong.
- **environment issue**: service, browser, dependency, or config is missing.
- **flaky timing**: evidence shows race, animation, async state, or polling issue.
- **data/setup issue**: required account, seed data, token, or permission is missing.
- **unclear**: not enough evidence; name the next artifact to collect.

If the classification is **flaky timing**, read `flaky-diagnosis.md` before proposing a fix. If the classification is **data/setup issue**, read `test-data.md` before changing fixtures or test data.

## Repair Rules

- Fix test code only when the artifact proves the test is wrong.
- Do not loosen assertions just to pass; replace generic checks with documented behavior.
- Do not add `time.sleep`; use Playwright assertions, request polling, or fixture setup.
- Do not add blind retries until the failure signature is classified and the retry is scoped to a known transient boundary.
- Keep a regression assertion for the failure if the bug is fixed in test code.
- Re-run the narrow failing test first, then the relevant suite.

## Output

Return:

- root cause classification;
- evidence used;
- files changed or proposed;
- verification command and result;
- remaining risk if the failure could not be reproduced.
