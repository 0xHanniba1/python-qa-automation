# Python QA Automation

English | [中文说明](#中文说明)

A Codex skill for QA analysis and Python pytest automation work around API testing and Web UI testing.

Use it when you want Codex to plan, design, scaffold, extend, or repair QA automation from requirements, user stories, bug tickets, API docs, page flows, screenshots, existing pytest code, pytest failures, Playwright traces, contract/schema needs, test data needs, or flaky test symptoms.

This repo is a skill, not a standalone test framework. Codex reads `SKILL.md`, follows the reference guides, and uses the helper scripts when a task needs scaffolding or validation.

## What It Covers

- Scaffold a small API automation project with `pytest` and `requests`.
- Scaffold a Web UI automation project with `pytest-playwright`.
- Turn Swagger, OpenAPI, Postman, Markdown API docs, endpoint lists, or cURL examples into a coverage matrix before code.
- Turn requirements, user stories, bug tickets, and regression scope into prioritized test points before code.
- Add API schema, contract, compatibility, permission, and error-code matrices when the source material supports them.
- Turn page flows or screenshots into Playwright test steps, stable locators, assertions, and data notes.
- Handle advanced UI scope such as mobile/Appium guidance, visual regression, multi-tab/window, uploads, downloads, dialogs, iframes, and browser state when requested.
- Extend an existing pytest project while preserving its current layout, fixtures, naming, and commands.
- Triage pytest and Playwright failures from tracebacks, assertion diffs, logs, screenshots, videos, and traces.
- Handle test data ownership, setup, cleanup, and production safety checks.
- Diagnose flaky tests caused by timing, waits, dynamic UI, shared data, or parallel execution.
- Add CI/Jenkins, Allure/reporting, release gates, and lightweight performance smoke checks when explicitly requested and scoped.

## Modes

### API Mode

API mode generates or extends endpoint-driven tests.

Default scaffold:

- `pyproject.toml`
- `.env.example`
- `src/<package>/api_client.py`
- `tests/conftest.py`
- `tests/api/test_health.py`

The generated project uses `API_BASE_URL` and `API_TOKEN` from environment variables. It skips real network tests when `API_BASE_URL` is missing.

### UI Mode

UI mode generates or extends browser-driven tests.

Default scaffold:

- `pyproject.toml`
- `.env.example`
- `pages/home_page.py`
- `tests/conftest.py`
- `tests/e2e/test_smoke.py`

The generated project uses `WEB_BASE_URL` and `WEB_SMOKE_TEXT` from environment variables. Playwright tracing, video, and screenshots are configured to keep failure artifacts.

## Usage

Install or clone this repo into your configured Codex skills directory, then invoke the skill by name:

```text
$python-qa-automation scaffold an API pytest project for these endpoints
$python-qa-automation create UI tests for this login and checkout flow
$python-qa-automation analyze this pytest failure and fix the root cause
```

When a request mixes API and UI automation, choose one mode first. In UI mode, API calls are allowed for setup, cleanup, or server-side checks tied to the UI flow, but the skill will not generate broad API coverage at the same time.

## Helper Scripts

Scaffold a new project:

```bash
python scripts/scaffold.py --mode api --out <output-dir> --project-name <name>
python scripts/scaffold.py --mode ui --out <output-dir> --project-name <name>
```

Inspect an existing project:

```bash
python scripts/inspect_project.py <project-dir>
```

Validate a generated project:

```bash
python scripts/validate_generated.py <output-dir>
python scripts/validate_generated.py <output-dir> --collect
```

For UI projects, install browsers before a real Playwright run:

```bash
python -m playwright install chromium
```

## What To Provide

For API work, provide one of:

- Swagger or OpenAPI files
- Postman collections
- Markdown API docs
- endpoint lists
- cURL examples
- existing API tests
- pytest output

For UI work, provide one of:

- a page flow
- screenshots
- target URLs
- existing Playwright tests
- Playwright traces, screenshots, or videos
- pytest output

For data-heavy scenarios, include how records should be created, who owns them, how they can be cleaned up, and whether the target environment is disposable.

## Boundaries

- It does not build hybrid API and UI frameworks by default.
- It does not add CI, Jenkins, Allure, Appium, visual regression, desktop automation, or performance testing by default; those are opt-in and must be scoped.
- It does not create `.env`, store credentials, call production systems, or invent real tokens.
- It does not add an LLM dependency inside generated test projects.
- It does not treat skipped dependency collection as a pass. `validate_generated.py --collect` returns `status: partial` when required project dependencies are missing.

## Repository Layout

```text
SKILL.md
agents/openai.yaml
references/
scripts/
```

`SKILL.md` routes each task. `references/` contains test design, API, API contract, UI, advanced UI, delivery integration, existing project, failure, test data, and flaky diagnosis rules. `scripts/` contains the project inspector, scaffold generator, and generated-project validator.

## 中文说明

这是一个面向测试分析和 Python 自动化测试的 Codex skill，覆盖 API 测试和 Web UI 测试。

它适合让 Codex 根据需求、用户故事、bug 单、API 文档、页面流程、截图、现有 pytest 项目、pytest 失败输出、Playwright trace、契约/schema 需求、测试数据需求，或者不稳定测试现象，去规划、设计、生成、扩展或修复一套可维护的测试方案和 Python 自动化测试项目。

这个仓库本身不是独立测试框架。Codex 会读取 `SKILL.md`，按 `references/` 里的规则判断任务类型，并在需要时调用 `scripts/` 里的辅助脚本做脚手架生成、项目检查和结果校验。

### 能做什么

- 生成 `pytest` + `requests` 的 API 自动化测试项目。
- 生成 `pytest-playwright` 的 Web UI 自动化测试项目。
- 把 Swagger、OpenAPI、Postman、Markdown API 文档、接口清单或 cURL 示例整理成覆盖矩阵，再写测试代码。
- 把需求、用户故事、bug 单和回归范围整理成优先级明确的测试点，再决定是否写自动化。
- 在资料支持时补充 API schema、契约、兼容性、权限矩阵和错误码矩阵。
- 把页面流程或截图整理成 Playwright 步骤、稳定定位器、断言和测试数据说明。
- 在明确要求时处理移动端/Appium 指导、视觉回归、多标签/窗口、上传、下载、弹窗、iframe 和浏览器状态等 UI 专项。
- 在已有 pytest 项目里补测试，尽量沿用当前目录结构、fixture、命名和运行命令。
- 根据 pytest 和 Playwright 的 traceback、断言差异、日志、截图、视频和 trace 分析失败原因。
- 处理测试数据的归属、准备、清理和生产环境安全边界。
- 诊断由等待、动态页面、共享数据、并发执行等原因造成的不稳定测试。
- 在明确要求并限定范围时补充 CI/Jenkins、Allure/报告、发布门禁和轻量性能冒烟检查。

### API 模式

API 模式用于接口驱动的测试。

默认脚手架包括：

- `pyproject.toml`
- `.env.example`
- `src/<package>/api_client.py`
- `tests/conftest.py`
- `tests/api/test_health.py`

生成项目通过环境变量读取 `API_BASE_URL` 和 `API_TOKEN`。如果没有设置 `API_BASE_URL`，真实网络测试会跳过。

### UI 模式

UI 模式用于浏览器驱动的测试。

默认脚手架包括：

- `pyproject.toml`
- `.env.example`
- `pages/home_page.py`
- `tests/conftest.py`
- `tests/e2e/test_smoke.py`

生成项目通过环境变量读取 `WEB_BASE_URL` 和 `WEB_SMOKE_TEXT`。Playwright trace、视频和截图默认只在失败时保留。

### 怎么用

把这个仓库安装或克隆到你的 Codex skills 目录，然后按 skill 名称调用：

```text
$python-qa-automation scaffold an API pytest project for these endpoints
$python-qa-automation create UI tests for this login and checkout flow
$python-qa-automation analyze this pytest failure and fix the root cause
```

如果同一个需求同时包含 API 和 UI 自动化，先选一种模式。UI 模式下可以用 API 做数据准备、清理或服务端结果校验，但不会同时生成一整套 API 覆盖。

### 辅助脚本

生成新项目：

```bash
python scripts/scaffold.py --mode api --out <output-dir> --project-name <name>
python scripts/scaffold.py --mode ui --out <output-dir> --project-name <name>
```

检查已有项目：

```bash
python scripts/inspect_project.py <project-dir>
```

校验生成项目：

```bash
python scripts/validate_generated.py <output-dir>
python scripts/validate_generated.py <output-dir> --collect
```

UI 项目真实运行前，需要先安装浏览器：

```bash
python -m playwright install chromium
```

### 适合提供什么材料

API 测试可以提供：

- Swagger 或 OpenAPI 文件
- Postman collection
- Markdown API 文档
- 接口清单
- cURL 示例
- 现有 API 测试
- pytest 输出

UI 测试可以提供：

- 页面流程
- 截图
- 目标 URL
- 现有 Playwright 测试
- Playwright trace、截图或视频
- pytest 输出

涉及数据创建、修改或删除时，最好说明数据怎么准备、归谁所有、如何清理，以及目标环境是不是可以随时重置。

### 边界

- 默认不做 API 和 UI 混合框架。
- 默认不会主动加入 CI、Jenkins、Allure、Appium、视觉回归、桌面自动化或性能测试；这些属于按需开启，并且需要明确范围。
- 不创建 `.env`，不保存凭据，不默认调用生产环境，也不编造真实 token。
- 不在生成的测试项目里加入 LLM API 依赖。
- 不把缺依赖导致的 collection 跳过当成通过。`validate_generated.py --collect` 在缺少项目依赖时会返回 `status: partial`。

### 仓库结构

```text
SKILL.md
agents/openai.yaml
references/
scripts/
```

`SKILL.md` 负责路由任务。`references/` 里是测试设计、API、API 契约、UI、UI 专项、交付集成、已有项目、失败分析、测试数据和不稳定测试诊断规则。`scripts/` 里是项目检查器、脚手架生成器和生成项目校验器。
