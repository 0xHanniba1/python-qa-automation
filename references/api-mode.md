# API Mode

Use API mode for endpoint-driven automation.

## Baseline

- Generate `pytest + requests` for new projects.
- Use `requests.Session` in a small API client.
- Use `API_BASE_URL` and `API_TOKEN` from the environment.
- Skip real network tests when `API_BASE_URL` is missing.
- Keep output flat by default: one client module, one `tests/api/` directory.
- For existing projects, preserve their current client, fixture, and directory conventions.
- The MVP scaffold includes `GET /health -> 200`; keep that smoke only when the source material confirms it, otherwise replace it with a source-backed endpoint before claiming the route is complete.

## API Input Triage

- Structured OpenAPI/Swagger/Postman: parse or inspect the document before designing tests. Keep endpoint parsing, naming, test-case numbering, and code generation inside the selected route; do not invoke another skill automatically.
- Markdown or free-form docs: extract endpoint method, path, auth, parameters, request body, response shape, and documented errors before writing tests.
- Existing tests: inspect current fixtures and API client first; add only the missing coverage.
- cURL examples: convert headers, query params, body, and expected response into a documented test case before code.

## Test Design

Cover only behavior the API document supports:

- Happy path with required fields.
- Missing, empty, malformed, boundary, and type-invalid parameters.
- Auth missing/invalid/insufficient role when auth is documented.
- Permission matrix for documented roles, scopes, tenants, ownership, or resource visibility.
- Pagination defaults, limits, and out-of-range inputs when pagination exists.
- Idempotency and duplicate submission only when the endpoint shape implies it.
- File upload only when `multipart/form-data` or an upload endpoint is documented.
- Schema and contract checks when OpenAPI/Swagger, JSON Schema, enum, nullable, or compatibility expectations are available.

Before code, create a compact coverage matrix:

| Endpoint | Scenario | Expected result | Fixture/data needed | Automation layer |
|---|---|---|---|---|

Do not generate endpoint code until each scenario has an expected status or response assertion.

For POST/PUT/PATCH/DELETE, login, upload, and cross-request flows, read `test-data.md` and add ownership, cleanup, and production-safety notes to the coverage matrix before code.

For schema validation, contract testing, compatibility, permission matrices, or error-code matrices, read `api-contracts.md` before code.

## Generated Files

Expected baseline files:

- `pyproject.toml`
- `.env.example`
- `src/<package>/api_client.py`
- `tests/conftest.py`
- `tests/api/test_health.py`

Add endpoint-specific tests as `tests/api/test_<resource>.py`. Do not put endpoint paths or tokens in filenames when they contain private business data.

## Assertions

- Assert documented response fields, not only `status_code < 500`.
- Validate response schema when a schema contract is available; check required fields, type, enum, nullable, array item shape, and additional-property rules when documented.
- For error paths, assert the documented error code/message shape when available.
- For auth tests, separate missing token, invalid token, and insufficient permission only when the API distinguishes them.
- For mutating endpoints, verify created state only in a non-production-safe environment or with explicit cleanup.
- For eventual consistency, poll a documented read endpoint with a timeout instead of adding fixed sleeps.

## Do Not

- Do not create a five-layer enterprise framework unless the user explicitly asks for it.
- Do not call production by default.
- Do not use live credentials in examples.
- Do not make every status code assertion generic; assert documented response fields where possible.
- Do not leave created records behind unless the environment is disposable and the output says so.
- Do not invent schema expectations that are absent from the API document or observed contract.
