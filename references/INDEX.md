# Reference index

先读[接入与版本选择](runtime.md)，再按任务查阅专题。共享目录也包含带版本标识的历史案例，按标题和段落核对适用范围。

| 任务 | 6.3GA | 7.1GA |
|---|---|---|
| 表单 | [事件与权限](63ga/mcp/6.3GA表单事件与权限建模.md) | [事件与权限](7ga/mcp/7平台表单事件与权限建模.md) |
| BO 视图 | [SQL 建模](63ga/mcp/6.3GA%20BO视图SQL建模.md) | [SQL 建模](7ga/mcp/7平台BO视图SQL建模.md) |
| 台账 | [数据窗口](63ga/mcp/6.3GA数据窗口建模.md) | [数据视图](7ga/mcp/7平台台账与数据视图.md) |
| 应用 | [应用生命周期](shared/01-建模/应用/应用生命周期建模.md) | [应用生命周期](7ga/mcp/7平台应用生命周期.md) |
| 排查 | [流程卡住](shared/06-运维排错/流程卡住的排查.md) | [日志与线程](7ga/mcp/7平台日志与线程定位.md) |


## AWS 6.3GA

Start with `63ga/mcp/6.3GA差异与适配.md`, then use the modeling and operations topics in the same folder tree. The 6.3GA Java source origin is documented as a separate reference and should be treated as historical unless the runtime explicitly reports 6.3GA.

## AWS 7.1GA

Start with `7ga/mcp/7平台能力结项盘点.md`, `7ga/mcp/7平台完善计划.md`, and `7ga/mcp/7平台差异与适配.md`. The local single-node conclusion, transaction observation, transaction guard, application lifecycle, data-window, form, and MCP topics are in the 7GA tree.

## Shared

Use `shared/00-总览-平台架构.md`, the Gradle and frontend separation topics, delivery guidance, and operations rules for cross-version practices.

## Evidence labels

Treat wording such as `实测`, `隔离验证`, `静态核对`, `推断`, and `待验证` as part of the evidence model. Do not promote a local single-node test into a universal version guarantee.
