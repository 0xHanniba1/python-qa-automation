# Advanced UI

Use this reference for mobile browser emulation, advisory native/hybrid Appium scoping, visual regression, screenshot baselines, multi-tab/window, downloads, uploads, dialogs, iframes, browser permissions, storage state, and complex browser context.

Native/hybrid Appium implementation is outside this skill. For those requests, produce requirements, risks, environment prerequisites, and a handoff only; do not add Appium code or dependencies and do not invoke another skill automatically.

## Scope First

Before code, identify:

- target: desktop web, mobile web, native mobile, hybrid app, or responsive layout;
- browser/device matrix and why each target matters;
- artifact expectation: trace, screenshot, video, visual diff, downloaded file, uploaded file, or console/network evidence;
- environment constraints: browser install, device farm, emulator/simulator, Appium server, test files, permissions, and CI support.

Do not add visual regression or mobile-web coverage unless explicitly requested or clearly required by the user's target.

## Mobile And Appium

- Use Playwright device emulation for mobile web when native app behavior is not required.
- For native or hybrid mobile automation, identify the required Appium driver, server, device farm or simulator, app build, capabilities, and reset strategy for the handoff.
- Keep Appium work separate from the pytest-playwright scaffold. Do not generate Appium project files, dependencies, or executable tests in this skill.
- Record device, OS, app build, orientation, permissions, and reset strategy.
- Avoid sharing mutable accounts across parallel mobile runs.

## Visual Regression

Before visual code, define:

| Page/state | Baseline source | Viewport/device | Masked regions | Diff tolerance | Update rule |
|---|---|---|---|---|---|

Rules:

- Use stable data and deterministic viewport.
- Mask or avoid timestamps, random ids, ads, animations, cursors, loading indicators, and third-party widgets.
- Do not update baselines automatically in normal test runs.
- Pair visual assertions with at least one semantic assertion so the failure is diagnosable.

## Multi-Tab, Dialogs, Iframes

- For new tabs/windows, wait for the popup event and assert the new page URL or visible state.
- For dialogs, register the dialog handler before the action that triggers it.
- For iframes, use frame locators and assert frame-specific state.
- Keep context/page ownership clear in fixtures so teardown closes extra pages.

## Uploads And Downloads

- Keep upload fixtures small and committed only when they are safe sample files.
- Use temporary files for generated uploads.
- For downloads, wait for the download event, verify filename/content type/content, then clean up artifacts.
- Do not store downloaded files in the repo unless they are expected golden artifacts.

## Browser State

- Use storage state only when it makes tests faster without hiding login regressions.
- Keep state files out of source control when they contain cookies, tokens, tenant ids, or personal data.
- Prefer explicit setup fixtures for tests that depend on permissions, geolocation, clipboard, camera, or notifications.
