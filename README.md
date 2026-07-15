# Python QA Automation

English | [中文说明](#中文说明)

A manually invoked Codex skill for QA analysis and Python pytest automation work around API testing and Web UI testing.

Use it when you want Codex to plan, design, scaffold, extend, or repair QA automation from requirements, user stories, bug tickets, API docs, page flows, screenshots, existing pytest code, pytest failures, Playwright traces, contract/schema needs, test data needs, or flaky test symptoms.

> **Status: Skill MVP.** The repository provides a small executable scaffold/inspection/validation core plus workflow instructions for Codex. It is not a standalone test framework, a production-ready framework generator, or proof that tests passed against a real target system.

Codex reads `SKILL.md`, follows the reference guides, and uses the helper scripts when a task needs scaffolding or validation. The skill is explicit-invocation only to avoid taking over generic Python, pytest, QA, CI, or failure-analysis requests.

## Capability Boundary

| Level | Available now |
|---|---|
| Bundled implementation | Generate minimal API/UI pytest scaffolds, inspect a Python test repository, and validate Python/TOML plus optional pytest collection |
| Codex workflow | Produce source-backed test matrices, make a small compatible change in an existing project, or classify a supplied failure using the rules in `SKILL.md` and `references/` |
| Advisory only | Native/hybrid Appium, broad visual-regression architecture, full performance engineering, and deployment-specific CI design |

The helper scripts do not discover business expectations. A source-backed oracle, target dependencies, environment access, and a real test command are still required before runtime behavior can be called verified.

## What It Covers

- Scaffold a small API automation project with `pytest` and `requests`.
- Scaffold a Web UI automation project with `pytest-playwright`.
- Turn Swagger, OpenAPI, Postman, Markdown API docs, endpoint lists, or cURL examples into a coverage matrix before code.
- Turn requirements, user stories, bug tickets, and regression scope into prioritized test points before code.
- Add API schema, contract, compatibility, permission, and error-code matrices when the source material supports them.
- Turn page flows or screenshots into Playwright test steps, stable locators, assertions, and data notes.
- Provide advanced browser guidance for mobile web, visual regression, multi-tab/window, uploads, downloads, dialogs, iframes, and browser state. Native/hybrid Appium is advisory-only.
- Extend an existing pytest project while preserving its current layout, fixtures, naming, and commands.
- Triage pytest and Playwright failures from tracebacks, assertion diffs, logs, screenshots, videos, and traces.
- Handle test data ownership, setup, cleanup, and production safety checks.
- Diagnose flaky tests caused by timing, waits, dynamic UI, shared data, or parallel execution.
- Guide explicitly scoped CI/Jenkins, Allure/reporting, release-gate, and lightweight performance-smoke work; only locally checkable parts can be verified locally.

## Modes

### API Mode

API mode generates or extends endpoint-driven tests.

Default scaffold:

- `pyproject.toml`
- `.env.example`
- `src/<package>/api_client.py`
- `tests/conftest.py`
- `tests/api/test_health.py`

The generated project uses `API_BASE_URL` and `API_TOKEN` from environment variables. It skips real network tests when `API_BASE_URL` is missing. The MVP scaffold includes a `GET /health -> 200` sample; keep it only when that expectation is source-backed, otherwise replace it before treating the scaffold as a deliverable.

### UI Mode

UI mode generates or extends browser-driven tests.

Default scaffold:

- `pyproject.toml`
- `.env.example`
- `pages/home_page.py`
- `tests/conftest.py`
- `tests/e2e/test_smoke.py`

The generated project uses `WEB_BASE_URL` and `WEB_SMOKE_TEXT` from environment variables. Confirm a source-backed `WEB_SMOKE_TEXT` before treating the route as complete. Playwright tracing, video, and screenshots are configured to keep failure artifacts.

## Usage

Install the repository at one of the current Codex Skill discovery paths:

- User scope: `$HOME/.agents/skills/python-qa-automation`
- Repository scope: `$REPO_ROOT/.agents/skills/python-qa-automation`

For a user-scoped installation:

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/0xHanniba1/python-qa-automation.git \
  "$HOME/.agents/skills/python-qa-automation"
```

For one repository only, clone it to `<repo-root>/.agents/skills/python-qa-automation` instead. You can also ask Codex to use `$skill-installer` with this GitHub repository URL. Keep the final directory name `python-qa-automation`, then invoke the skill explicitly by name:

```text
$python-qa-automation turn the attached approved checkout requirement into a prioritized test matrix; stop before code
$python-qa-automation scaffold an API project for the documented GET /health -> 200 contract in a new empty target
$python-qa-automation diagnose the attached Playwright failure from evidence only; do not edit files
```

When a request mixes API and UI automation, choose one mode first. In UI mode, API calls are allowed for setup, cleanup, or server-side checks tied to the UI flow, but the skill will not generate broad API coverage at the same time.

## Helper Scripts

Scaffold a new project:

```bash
python3 scripts/scaffold.py --mode api --out <output-dir> --project-name <name>
python3 scripts/scaffold.py --mode ui --out <output-dir> --project-name <name>
```

Without `--force`, scaffolding rejects any non-empty target. Use `--force` only when explicitly replacing generated files in that target.

Inspect an existing project:

```bash
python3 scripts/inspect_project.py <project-dir>
```

Validate a generated project with its explicit mode:

```bash
python3 scripts/validate_generated.py <output-dir> --mode api
python3 scripts/validate_generated.py <output-dir> --mode ui
python3 scripts/validate_generated.py <output-dir> --mode api --collect
python3 scripts/validate_generated.py <output-dir> --mode ui --collect
```

For an existing project, omit `--mode` for a generic Python/config check and use the project's own test command as the primary verification.

`--collect` imports project `conftest.py` and test modules, so run it only on trusted projects. Its default timeout is 60 seconds; adjust it explicitly with `--collect-timeout <seconds>` when needed.

For UI projects, install browsers before a real Playwright run:

```bash
python3 -m playwright install chromium
```

The bundled scripts require Python 3.11+. On Windows, replace `python3` with `py -3.11`; when working inside a target project, prefer its `.venv` interpreter.

## Repository Verification

Run the bundled regression tests and validate the eval corpus:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m json.tool evals/cases.json >/dev/null
```

If `skill-creator` is installed, also run its bundled `quick_validate.py` against this directory; its local path depends on how Codex is installed. These checks validate repository behavior and Skill structure. They do not replace running generated tests against an authorized target environment.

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
- It does not add CI, Jenkins, Allure, visual regression, desktop automation, or performance testing by default; those are opt-in and must be scoped.
- It does not implement native/hybrid Appium automation; it returns advisory requirements and a handoff.
- It does not create `.env`, store credentials, call production systems, or invent real tokens.
- It does not add an LLM dependency inside generated test projects.
- It does not treat skipped dependency collection as a pass. `validate_generated.py --collect` returns `status: partial` when required project dependencies are missing.

## Repository Layout

```text
SKILL.md
agents/openai.yaml
references/
scripts/
tests/
evals/cases.json
LICENSE
```

`SKILL.md` routes each task. `references/` contains the conditional workflow guidance. `scripts/` contains the project inspector, scaffold generator, and generated-project validator. `tests/` exercises bundled scripts, while `evals/cases.json` records the behavioral contract for future forward-testing.

## 中文说明

这是一个面向测试分析和 Python 自动化测试的手动触发 Codex skill，覆盖 API 测试和 Web UI 测试。

它适合让 Codex 根据需求、用户故事、bug 单、API 文档、页面流程、截图、现有 pytest 项目、pytest 失败输出、Playwright trace、契约/schema 需求、测试数据需求，或者不稳定测试现象，去规划、设计、生成、扩展或修复一套可维护的测试方案和 Python 自动化测试项目。

> **当前状态：Skill MVP。** 仓库包含可执行的最小脚手架、项目检查和校验脚本，以及供 Codex 执行的工作流规则；它不是独立测试框架、生产级框架生成器，也不代表生成测试已经在真实系统上通过。

实现边界：`scripts/` 提供确定性的脚手架、项目检查和静态/collection 校验；`SKILL.md` 与 `references/` 指导 Codex 做测试设计、已有项目适配和失败分类；原生/混合 Appium、完整性能工程及平台特定 CI 架构仅提供范围分析和交接建议。

### 能做什么

- 生成 `pytest` + `requests` 的 API 自动化测试项目。
- 生成 `pytest-playwright` 的 Web UI 自动化测试项目。
- 把 Swagger、OpenAPI、Postman、Markdown API 文档、接口清单或 cURL 示例整理成覆盖矩阵，再写测试代码。
- 把需求、用户故事、bug 单和回归范围整理成优先级明确的测试点，再决定是否写自动化。
- 在资料支持时补充 API schema、契约、兼容性、权限矩阵和错误码矩阵。
- 把页面流程或截图整理成 Playwright 步骤、稳定定位器、断言和测试数据说明。
- 在明确要求时处理移动 Web、视觉回归、多标签/窗口、上传、下载、弹窗、iframe 和浏览器状态等 UI 专项；原生/混合 Appium 仅提供建议和交接范围。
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

生成项目通过环境变量读取 `API_BASE_URL` 和 `API_TOKEN`。如果没有设置 `API_BASE_URL`，真实网络测试会跳过。MVP 脚手架内置 `GET /health -> 200` 示例；只有资料明确支持这个预期时才能保留，否则必须替换后再把脚手架视为交付结果。

### UI 模式

UI 模式用于浏览器驱动的测试。

默认脚手架包括：

- `pyproject.toml`
- `.env.example`
- `pages/home_page.py`
- `tests/conftest.py`
- `tests/e2e/test_smoke.py`

生成项目通过环境变量读取 `WEB_BASE_URL` 和 `WEB_SMOKE_TEXT`。把 route 标记为完成前，必须先确认有资料支持的 `WEB_SMOKE_TEXT`。Playwright trace、视频和截图默认只在失败时保留。

### 怎么用

把仓库安装到当前 Codex 支持的任一 Skill 发现路径：

- 用户级：`$HOME/.agents/skills/python-qa-automation`
- 项目级：`$REPO_ROOT/.agents/skills/python-qa-automation`

用户级安装示例：

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/0xHanniba1/python-qa-automation.git \
  "$HOME/.agents/skills/python-qa-automation"
```

只给单个仓库使用时，改为克隆到 `<repo-root>/.agents/skills/python-qa-automation`。也可以让 Codex 使用 `$skill-installer` 从这个 GitHub 仓库安装；这里不假设具体 CLI 语法。保留最终目录名 `python-qa-automation`，然后按 skill 名称显式调用：

```text
$python-qa-automation turn the attached approved checkout requirement into a prioritized test matrix; stop before code
$python-qa-automation scaffold an API project for the documented GET /health -> 200 contract in a new empty target
$python-qa-automation diagnose the attached Playwright failure from evidence only; do not edit files
```

如果同一个需求同时包含 API 和 UI 自动化，先选一种模式。UI 模式下可以用 API 做数据准备、清理或服务端结果校验，但不会同时生成一整套 API 覆盖。

### 辅助脚本

生成新项目：

```bash
python3 scripts/scaffold.py --mode api --out <output-dir> --project-name <name>
python3 scripts/scaffold.py --mode ui --out <output-dir> --project-name <name>
```

不带 `--force` 时，脚手架会拒绝任何非空目标目录。只有明确需要替换该目录中的生成文件时才使用 `--force`。

检查已有项目：

```bash
python3 scripts/inspect_project.py <project-dir>
```

按明确模式校验生成项目：

```bash
python3 scripts/validate_generated.py <output-dir> --mode api
python3 scripts/validate_generated.py <output-dir> --mode ui
python3 scripts/validate_generated.py <output-dir> --mode api --collect
python3 scripts/validate_generated.py <output-dir> --mode ui --collect
```

已有项目不传 `--mode`，此时 validator 只做通用 Python/config 检查；主要验证仍应使用项目自己的测试命令。

`--collect` 会导入项目的 `conftest.py` 和测试模块，因此只对可信项目运行。默认超时为 60 秒；需要时用 `--collect-timeout <seconds>` 明确调整。

UI 项目真实运行前，需要先安装浏览器：

```bash
python3 -m playwright install chromium
```

辅助脚本要求 Python 3.11+。Windows 可把 `python3` 替换为 `py -3.11`；已有项目优先使用其 `.venv` 解释器。仓库自测和 eval JSON 校验命令见上面的 `Repository Verification`。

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
- 默认不会主动加入 CI、Jenkins、Allure、视觉回归、桌面自动化或性能测试；这些属于按需开启，并且需要明确范围。
- 不实现原生/混合 Appium 自动化，只输出前置条件、风险和交接建议。
- 不创建 `.env`，不保存凭据，不默认调用生产环境，也不编造真实 token。
- 不在生成的测试项目里加入 LLM API 依赖。
- 不把缺依赖导致的 collection 跳过当成通过。`validate_generated.py --collect` 在缺少项目依赖时会返回 `status: partial`。

### 仓库结构

```text
SKILL.md
agents/openai.yaml
references/
scripts/
tests/
evals/cases.json
LICENSE
```

`SKILL.md` 负责路由任务，`references/` 保存按需加载的工作流规则，`scripts/` 包含项目检查器、脚手架生成器和生成项目校验器。`tests/` 验证辅助脚本，`evals/cases.json` 记录后续 forward-test 应保持的行为契约。
