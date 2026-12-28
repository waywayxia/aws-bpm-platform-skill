---
name: aws-bpm-platform
metadata:
  version: "0.3.15"
description: >-
  Use this skill when working on 炎黄盈动 AWS PaaS BPM modeling, MCP tools,
  workflow forms, BO/DW reports, dictionaries, application lifecycle,
  Java event extensions, transaction diagnostics, or audit/compliance changes.
  适用于炎黄盈动 AWS PaaS 的流程建模、表单脚本、会签、字典、数据窗口、MCP 接入、Java 二开和运维排错。
  It covers AWS 6.3GA and 7.1GA with explicit version separation, evidence-first
  verification, safe MCP operations, and rollback-aware troubleshooting.
---

# AWS BPM Platform Skill

## 开始任务

先读 [运行时接入与任务路由](references/runtime.md) 和 [版本索引](references/INDEX.md)。按目标版本只读相关专题，中文提问用中文交付。AWS 指炎黄盈动平台。不要为 Amazon Web Services 任务使用本技能。

- 需要安装、升级或诊断本机连接时，先按[环境检查](references/runtime.md#本机环境检查)运行 [check_environment.py](scripts/check_environment.py)。离线问答不触发登录。
- 已确认是本机 7.1GA 且用户要求准备运行环境时，按[自动准备](references/runtime.md#自动准备运行包)核验固定版本后运行 [prepare_runtime.py](scripts/prepare_runtime.py)。按[实例身份](references/runtime.md#选择实例身份)区分只读、建模与普通办理，切勿把管理员登录带入普通进程。
- 7.1GA 多人测试先按[待办与角色核对](references/runtime.md#按本人待办选择连接)确认当前实例、账号和节点。只有唯一匹配且已获授权时使用对应连接，不能把推荐结果当作提交指令。
- 7.1GA 新建独立测试业务应用时，先看[业务交付脚手架](references/runtime.md#新建独立业务应用)。用 `templates` 区分单表、主子表、金额分级、动态派单、主管审批、合同会签与年度预算模板，查重并核对小组与作用域，再按获准范围逐步交付。历史项目只读核对。
- 未连接时交付设计和待验证步骤。连接时先查状态、工具名、参数 Schema、作用域，再按任务选用对应只读、业务、建模或应用管理连接。
- Java 应用提供服务端实现。不要从参考文档中拷贝历史应用 ID、账号、会话、主机或测试单号。脚本或运行包缺失时先说明依赖，不能凭 Skill 中的示例断言已部署。
- 原项目有 `AGENTS.md` 时遵循项目约定。只更新用户授权维护的源文档；不要写入安装后的 Skill 副本。

- 7.1GA 动态责任子表用 plan-roster，固定双人清单用 plan-rollup，见[采购需求配置](references/runtime.md#可配置总分总)。
- 7.1GA 预算巡检用 `budget_rollup_scan`，单计划状态查询使用单独绑定预算应用的 `budget_rollup_status`，按[运行指引](references/runtime.md#新建独立业务应用)核查，受控补偿使用单独的预览和执行入口，禁止自动重放。

## Purpose

Use this skill to help an agent understand, model, test, diagnose, and document AWS PaaS BPM projects. The bundled references summarize the 6.3GA and 7.1GA knowledge bases. Keep version-specific conclusions separate.

## Version selection

At the start of every task, determine the target platform from the user, runtime endpoint, or application package.

- Use `references/63ga/` for AWS 6.3GA.
- Use `references/7ga/` for AWS 7.1GA.
- Use `references/shared/` for cross-version implementation and delivery rules.
- If the runtime version is unclear, inspect the platform before making a write or modeling decision.

Never reuse 6.3GA paths, command transport, Java signatures, form APIs, event names, or permissions on 7.1GA without a version-specific readback.

## Working procedure

1. Read the relevant reference index and existing topic before creating a new document.
2. Identify the exact application, process definition, form, BO, DW, or task instance.
3. Prefer read-only discovery before a write.
4. For modeling changes, use the smallest supported parameters and preserve omitted content.
5. For application and tool changes, back up the package or configuration and verify the target scope.
6. For native page behavior, use the real page flow when a direct API would bypass the behavior under test.
7. After every write, read back the model, application state, task state, formal comments, BO rows, logs, or tool catalog as appropriate.
8. Treat timeouts and unknown responses as unknown outcomes. Do not replay automatically.
9. Record measured evidence, static evidence, and unverified assumptions separately.
10. When maintaining the source knowledge base, update the relevant topic and the operations index in the same delivery.

## Modeling guidance

### Process and task work

Use process definition IDs, task definition IDs, and task instance IDs explicitly. For completion, write the formal comment with the platform comment API before completing the task. Check the next task, process state, comment count, and business BO after completion.

Use visual node or process events when the behavior should be understandable to a user. Global process events are a last resort because their behavior is difficult to see in the designer.

For total–detail–total workflows, use an explicit parent plan ID, child task or child process association, summary values, and an interrupt-signal or equivalent completion gate. Do not use a post-completion hook as the only mechanism for determining whether all child work has been aggregated.

### Forms and scripts

A form update must preserve existing fields, grids, permissions, scripts, and layout unless the requested change explicitly replaces them. Prefer `scriptPatch` for a narrow change. Verify main form fields, child-table rows, field status, child-table status, event targets, approval record placement, and read-only behavior through a real page when possible.

For 7.1GA, the common script events and targets include form, field, grid, and grid-field scopes. Treat 6.3GA script and PC template behavior as a separate contract.

### BO and data-window reports

Use the platform's BO and DW modeling tools with plan, validate, apply, and readback. A DW source, form, process definition, entity model, and child view have different IDs. Preserve existing columns and filters during updates. Do not accept arbitrary SQL from user input.

For row-level visibility, configure server-side data scope or a supported SQL-format event with a fixed sentinel and a server-side identity check. Hiding a button does not provide authorization.

### Dictionaries and application resources

A basic dictionary is a maintenance data window. A grid dictionary maps one query result row into form fields. Record these as distinct modeling patterns. For application lifecycle work, distinguish package deployment, application reload, and JVM restart.

## Diagnostics and transactions

When a process or thread is stuck, start with the platform-native log and SLA/thread endpoints. Discover the actual log file name first. Use bounded tail windows and bounded thread snapshots.

A request-context clear, statement close, connection return, task failure, or `Future.cancel(true)` does not prove that a `LocalTxManager` transaction ended. The code that begins a transaction owns the matching commit or rollback on the same thread. Use independent-connection readback to verify committed state.

For 7.1GA transaction observation, check the Agent mode, transformed targets, `TX_READY`, activity records, thread ID, transaction age, origin, and cleanup after rollback. Never let a diagnostic agent commit, roll back, or terminate an arbitrary business thread.

For the configurable transaction guard, require a published rule version, a matching Agent mode, zero in-flight guarded requests, and a successful status read before enabling. Keep the default disabled. A warning mode observes failures without changing the native result. Rollback mode commits only after the native response, task completion, connection ownership, and failure marker checks all succeed.

## Security and credential rules

- Never place SID, password, bootstrap secret, or private key material in references, scripts, logs, screenshots, or Git history.
- Use environment variables, OS keychain, or a user-entered short-lived session.
- Keep business and administrator sessions separate.
- Never inject administrator credentials into a business MCP process.
- Do not allow ordinary accounts to call application lifecycle, tool-definition, transaction, thread, or log administration actions.
- Do not publish, install, upgrade, or change listeners without an explicit authorized scope.

## Documentation output

Every completed task should state the platform version, environment scope, measured results, unverified limits, changed files, and rollback or cleanup status. Add new troubleshooting cases to the operations index. Link scripts to the actual exported script path when one is included.

## Reference map

- Start with [the version index](references/INDEX.md). Use the [topic directory](references/README.md) for more detail.
- `references/63ga/` contains 6.3GA-specific reference topics.
- `references/7ga/` contains 7.1GA-specific reference topics.
- `references/shared/` contains cross-version and delivery topics.
