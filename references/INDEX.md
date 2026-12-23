# Reference index

The references are grouped by platform version.

## AWS 6.3GA

Start with `63ga/mcp/6.3GA差异与适配.md`, then use the modeling and operations topics in the same folder tree. The 6.3GA Java source origin is documented as a separate reference and should be treated as historical unless the runtime explicitly reports 6.3GA.

## AWS 7.1GA

Start with `7ga/mcp/7平台能力结项盘点.md`, `7ga/mcp/7平台完善计划.md`, and `7ga/mcp/7平台差异与适配.md`. The local single-node conclusion, transaction observation, transaction guard, application lifecycle, data-window, form, and MCP topics are in the 7GA tree.

## Shared

Use `shared/00-总览-平台架构.md`, the Gradle and frontend separation topics, delivery guidance, and operations rules for cross-version practices.

## Evidence labels

Treat wording such as `实测`, `隔离验证`, `静态核对`, `推断`, and `待验证` as part of the evidence model. Do not promote a local single-node test into a universal version guarantee.
