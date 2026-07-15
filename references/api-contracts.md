# API Contracts

Use this reference for OpenAPI/Swagger, JSON Schema, response schema, contract testing, enums, nullable fields, backward compatibility, permissions, roles, scopes, tenants, ownership, and error-code coverage.

## Contract Intake

Before code, identify:

- contract source: OpenAPI, Swagger, JSON Schema, Postman, markdown, or observed production/staging behavior;
- endpoint method/path and operation id when available;
- request schema, response schema, status codes, headers, content types, and error shape;
- auth scheme, roles/scopes, tenant/owner boundaries, and resource visibility rules;
- compatibility expectation: additive-only, strict, consumer-driven, or unknown.

Do not infer strict schema rules when the contract is absent or known to be incomplete.

## Schema Matrix

Add these columns to the API coverage matrix when schema matters:

| Endpoint | Scenario | Contract source | Schema checks | Compatibility risk | Expected result |
|---|---|---|---|---|---|

Schema checks may include:

- required fields present;
- field type and array item shape;
- enum values;
- nullable vs missing fields;
- object nesting;
- additional properties when the contract is strict;
- content type and response headers;
- documented error body shape.

## Permission Matrix

For role/scope/tenant/owner behavior, create:

| Endpoint | Actor | Resource ownership | Scope/role | Expected status | Expected body |
|---|---|---|---|---|---|

Keep permission tests small and explicit. Separate missing auth, invalid auth, insufficient role, cross-tenant access, and non-owner access only when the product distinguishes them.

## Error-Code Matrix

For documented errors, create:

| Endpoint | Input/problem | Expected status | Error code | Message/body shape |
|---|---|---|---|---|

Assert stable machine-readable fields first, such as `code`, `type`, or `field`. Treat localized or copy-edited human messages as lower-stability unless the product contract requires exact text.

## Implementation Guidance

- Prefer project-native schema tools if already present.
- If adding dependencies is acceptable, use lightweight validation such as `jsonschema` for JSON Schema checks.
- Keep contract fixtures versioned and reviewable; do not download mutable specs at test runtime unless the project already does that.
- For backward compatibility, compare against a committed expected contract or consumer fixture.
- When the contract path, auth model, or expected error shape is unknown, keep the scenario blocked in the coverage matrix and request the missing authority. Do not generate a runnable or skipped placeholder test without a confirmed oracle.

## Do Not

- Do not treat undocumented observed fields as required.
- Do not make schema tests so strict that harmless additive fields break consumers unless strict compatibility is required.
- Do not combine every role and every input into a huge Cartesian matrix; choose risk-based representatives.
