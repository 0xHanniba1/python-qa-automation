# Test Data And Cleanup

Use this reference whenever tests create, mutate, delete, log in, upload, or depend on seed data.

## Data Strategy

Classify each scenario before code:

| Strategy | Use when | Rule |
|---|---|---|
| Read-only shared data | Test only reads stable catalog/config data | Never mutate it |
| Test-owned data | Test creates records through API/UI | Use a unique prefix and cleanup |
| Seeded fixture data | Environment provides known records/accounts | Verify existence before using |
| Disposable environment | Database resets after the run | State that cleanup is environment-level |

Prefer test-owned data for mutating tests. Use shared accounts only when the test does not change account profile, permissions, password, cart, preferences, or notification state.

## Naming And Isolation

- Use a unique run id in created names, emails, titles, and external ids.
- Keep identifiers in fixtures so cleanup can find the exact records.
- Avoid hardcoded names like `test user` or `demo product` for mutable records.
- In parallel runs, include worker id or UUID in mutable data.
- Do not rely on test order. Every test prepares the state it needs.

## Cleanup

Use the narrowest safe cleanup path:

1. Delete by exact id returned from create.
2. Delete by unique run prefix only in non-production environments.
3. Mark inactive only when deletion is not supported.
4. Leave records only in disposable environments, and report that boundary.

Cleanup should run in fixture teardown or `try/finally` for one-off flows. If cleanup fails, surface the record id and cleanup endpoint/path in the output. Do not hide cleanup failures behind a passing test.

## Environment Safety

- Do not run destructive tests against production by default.
- Require an explicit non-production signal before destructive cleanup, such as `ENVIRONMENT=staging` or a known fake base URL.
- Keep credentials, tokens, account ids, and tenant ids in environment variables.
- Do not commit `.env` or real account data.

## Matrix Addition

For each mutating scenario, add these columns or notes before code:

| Scenario | Setup data | Owner | Cleanup | Safe environments |
|---|---|---|---|---|

If any cell is unknown, keep the scenario blocked in the coverage matrix and ask for the missing detail. Do not generate a runnable or skipped placeholder test, and never invent production data.
