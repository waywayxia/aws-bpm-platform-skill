# AWS Dynamic MCP Server

7 平台跨终端复用管理员登录、更新或删除保存项、排查 `KEYCHAIN_UNAVAILABLE` 时，见[macOS 钥匙串管理](../mcp/7平台应用生命周期.md#macos-钥匙串管理)。

7.1GA 应用管理的授权范围、审计与只读预检见[管理服务账号的授权范围与审计](./7平台应用生命周期.md#管理服务账号的授权范围与审计)。

[7.1GA 全局回调与节点异常](../03-扩展开发/后端/事务与异常.md#15-全局回调能否识别节点异常)：七单对照，[只读复验](./examples/verify_7_auto_event.py)。

[7.1GA 跨应用事务作用域共享](../03-扩展开发/后端/事务与异常.md#14-跨应用事务作用域共享)：两个独立测试应用共享请求属性，[只读复验](./examples/verify_7_cross_scope.py)。

[7.1GA 同步回滚标记](../03-扩展开发/后端/事务与异常.md#13-同步回滚标记)：四组原生页面对照与[复验脚本](./examples/verify_7_rollback_only.py)。

[7.1GA 原生页面办理与 CMD 监听](../03-扩展开发/后端/事务与异常.md#12-原生页面办理与-cmd-监听)：原生 PC 页面六单对照，[只读复验](./examples/verify_7_cmd_tx.py)。

[7.1GA 流程事务实测](../03-扩展开发/后端/事务与异常.md#11-71ga-流程事务实测)：8 个实例对照默认办理、应用节点事务及调用方外层事务。[只读复验](./examples/verify_7_tx.py)。

[7 管理终止后的领用对账与补偿](./7平台采购跨流程联动与额度核对.md#管理终止后的领用对账与补偿)：按来源实例只读扫描，单独核对终止遗留占用。补偿限测试应用管理员 CMD。

[7 多批次领用与低库存预警](./7平台采购跨流程联动与额度核对.md#多批次领用与低库存预警)：跨批次占用、撤销、退回、出库及低库存预警。

[7 多品种多批次采购入库](./7平台采购跨流程联动与额度核对.md#多品种多批次采购入库)：子表选品、Excel 回填、退回、联合唯一防重与批次台账。

[7 实体 BO 增量索引](./7平台台账与数据视图.md#11-实体-bo-增量索引)复用 `model.plan`，支持单列及联合唯一、普通索引和存量查重。

[7 办公用品档案维护](./7平台台账与数据视图.md#10-办公用品档案维护)使用 `DW CREATE` 的 `maintenance` 和 `allowDelete`，默认均关闭。见[只读复验](./examples/verify_7_catalog.py)。

[7 办公用品库存占用与出库](./7平台采购跨流程联动与额度核对.md#办公用品库存占用与出库)已验证本地数据源 `_local`、库存争用、释放及账实核对。见[只读复验](./examples/verify_7_office_stock.py)。

[7 空应用首个流程](./7平台应用生命周期.md#空应用首个流程与设备申购验收)可直接用 `tasks` 创建可办理流程。见[实际建模参数](./examples/7-first-process-model.json)和[原单复验](./examples/verify_7_first_process.py)。

[7 存量采购拆税与流程回退](../05-实施交付/已运行流程的变更.md#7-平台存量采购拆税与流程回退)及[采购拆税与跨页统计](./7平台台账与数据视图.md#9-采购拆税与跨页统计)提供历史单、在途单、正常结束与终止对照。[只读复验](./examples/verify_7_tax_upgrade.py)。

把 AWS PaaS 后台维护的能力配置动态发布为多个语义明确的 MCP Tool。推荐通过 BPM 的 `cmd` JSON 接口调用后台；MCP Server 与 BPM 之间约定两个业务命令：

```text
POST {BPM地址前缀}/r/jd
      Content-Type: application/x-www-form-urlencoded; charset=UTF-8
      cmd=com.awspaas.user.apps.tools.mcpserver_capabilities
POST {BPM地址前缀}/r/jd
      Content-Type: application/x-www-form-urlencoded; charset=UTF-8
      cmd=com.awspaas.user.apps.tools.mcpserver_execute
```

后台命令应使用 AWS `@Controller` / `@Mapping` 实现，并返回 `ResponseObject` JSON。`cmd`、`sid`、参数命名和 `ResponseObject` 约定见本目录对应的 [AWS cmd 请求开发](../03-扩展开发/后端/AWS%20cmd请求开发.md)。

## 7 平台费用报销与逐行权限

[7 分页费用与子表交换权限](./7平台表单与主子表.md#分页费用核定与子表交换权限)含[已办翻页复验](./examples/verify_7_expense_grid.py)。[7 子表 Excel 导入验证](./7平台表单与主子表.md#7-子表-excel-导入与逐行保存)已验证单行、追加、整表预校验和原单回读。

[7 费用双子表与逐行核定](./7平台表单与主子表.md#费用双子表与逐行核定)使用 `fieldAccess`、`formPermissions`、附件组件和局部事件。[原单只读复验](./examples/verify_7_expense.py)。

## 7 平台表单选择与关联录入

[7 级联、选人派单与跨页关联录入](./7平台基础字典与网格字典.md#8-7-平台级联选人派单与跨页关联录入)已实测。主表 `addressPicker` 对应 `route.type=formUser`，子表 `targetGrid` 生成关联录入工具条。见[七笔原单复验](./examples/verify_7_choice.py)。

## 7 平台预算责任清单

[7 责任子表与异常重编](./7平台总分总业务案例.md#8-责任子表与异常重编)使用局部事件和本实例信号，支持部分重编、子任务终止补发、发起人撤销联动。[只读复验](./examples/verify_7_budget_roster.py)。

## 7 平台流程版本管理

[7 发布与回切实测](../05-实施交付/已运行流程的变更.md#7-平台发布与回切实测)已完成 V1 → V2 → V1，10 笔办结，34 条意见。多版本发起请先核对 `versionMatched`。见[只读复验](./examples/verify_7_version_switch.py)。

在 `model.plan` 中用 `insertApproval` 插入固定或累计审批，`updateApprovalTiers` 按任务 ID 修改金额和人员。见[7 草稿加审与调档](../05-实施交付/已运行流程的变更.md#7-平台存量草稿加审与调档)和[只读复验](./examples/verify_7_approval_tiers.py)。

本机 `MCP_TEST_V1` 共 **44 项**。2026-12-23 新增[事务增强规则与异常查询](7平台日志与线程定位.md#事务增强规则与异常查询)。2026-12-22 完成[事务查询和两项监听器工具发布](7平台应用生命周期.md#本机三项工具发布验收)。2026-12-19 增加 `diagnostic_process_snapshot`，见[7 单实例只读诊断](../06-运维排错/流程卡住的排查.md#7-平台单实例只读诊断)。此前新增 `list_process_versions` 和 `create_process_draft`，已验 1.0 → 2.0、1.0 → 1.1 及共享表单的权限隔离。见[7 版本管理与草稿复制](../05-实施交付/已运行流程的变更.md#7-平台流程版本与草稿复制)和[只读复验](./examples/verify_7_process_versions.py)。

## 7 平台按 BO 反查影响

影响分析上线时共 **36 项**。管理员用 `model_impact` 查询 BO 或字段的表单、条件、权限、视图及未办结数。先查 `coverage.gaps`，再判断引用。见[7 影响分析](../01-建模/建模总则与MCP工作流.md#7-平台修改前按-bo-反查影响)和[12 组复验](./examples/verify_7_model_impact.py)。

## 7 平台只读理解已有表单

表单说明上线时共 **35 项**，新增 `describe_form`（`form.describe`）。表单 ID 只看设计配置，流程定义 ID 另看该版的节点权限。7 张表单、28 个流程定义、9 个 BO 读取前后摘要一致。见[7 只读表单说明](./7平台表单事件与权限建模.md#7-平台只读理解已有表单)与[只读复验](./examples/verify_7_form_describe.py)。

## 7 平台只读理解已有流程

流程说明验收时 `MCP_TEST_V1` 共 **34 项**，新增 `describe_process`（`process.describe`）。管理员传具体 `processDefId`，先核对 `issues` 和 `pathAnalysis.complete/truncated`。28 份设计态定义共 48 条正向静态路径，26 笔历史实例唯一匹配，另有一份旧定义加载失败。见[7 只读流程说明](../01-建模/流程/流程模型基础.md#7-平台只读理解已有流程)和[复验脚本](./examples/verify_7_process_describe.py)。

## 7 平台退回与补正

[7 退回改道与补正直送](../02-流程引擎/流转控制.md#7-平台退回改道与补正直送)：`model.plan` 扩展顺序退回目标和分支退回，`task.complete` 仍须明确菜单和非空意见。7 笔通过、3 笔修复前对照；见[只读复验](./examples/verify_7_return_gateway.py)。

## 7 平台菜单选路与嵌套

[7 菜单选路与两层网关](../01-建模/流程/分支与网关.md#7-平台审核菜单与两层条件网关)：`menuActions` 配合 `USER_COMMENT`，支持两层排他、包容组合。5 份模型、16 笔办结。见[建模输入](./examples/7-nested-gateway-model.json)和[只读复验](./examples/verify_7_nested_gateway.py)。

## 7 平台单层网关

[7 金额选路与并行汇聚](../01-建模/流程/分支与网关.md#7-平台金额选路与并行汇聚)：`model.plan` 复用 `tasks[].branch`，本机 10 笔、36 条意见。见[三份模型输入](./examples/7-gateway-model.json)与[只读复验](./examples/verify_7_gateway.py)。该轮未新增工具，验收时为 33 项。

## 7 平台收回和撤销重办

收回专项验收时 `MCP_TEST_V1` 新增 `task.undo`、`process.revoke`，共 **31 项**。`model.plan` 新增 `allowTaskUndo`，`process.status.get` 可选 `includeMyTaskHistory:true`。本轮在独立设计版验证 8 笔办结、33 条正式记录以及过期请求、并签和非本人拒绝。见[用法、业务数据边界与复验](./7平台流程收回与撤销重办.md)。

## 7 平台协作工具开发状态

协作专项验收时 `MCP_TEST_V1` 为 **33 项**，`task.collaborate` 支持单人转办、加签、完成加签、收回加签及全员并签增减人。四笔设计态实例办结，29 条正式记录、零活动待办。见[7 平台协作实测](../02-流程引擎/流转控制.md#7-平台转办加签与并签增减人)、[输入与状态速查](./参数速查.md#7-平台协作工具)和[原单复验脚本](./examples/verify_7_collaboration.py)。

## 7 平台角色认领、抢先接收与比例会签

认领专项验收时 `MCP_TEST_V1` 为 **32 项**，新增 `task.claim`。`model.plan` 支持 `route.type=claimRole`、固定人员 `firstReceive` 和并签 `completionCondition`；`task.list.mine` 通过 `includeClaimable:true` 查询角色共享候选。`task.claim` 的 `operation` 为 `claim`、`unclaim` 或 `receive`，成功后必须回读任务归属，再用 `task.complete` 写正式审批意见。5 笔设计态实例已通过，详见[7平台任务分配专题](../02-流程引擎/任务分配与认领.md#7平台角色认领抢先接收与比例会签)及[复验输入](./examples/7-claim-verification.json)。

本机实测两人完成率 `0.25`、`0.50` 一人即结束，`0.51` 两人都提交才结束；只代表这三组本机样本。协作动作见上节。

## 7 平台采购跨流程实测

[申请、拆单、分批验收、合并付款](./7平台采购跨流程联动与额度核对.md)已实测退回、撤销重办、终止、并发占用与四个台账原单。`MCP_TEST_V1` 保持 29 项，更新 `model.plan` 和 `task.complete`。见[验收输入](./examples/7-purchase-model.json)与[只读复验](./examples/verify_7_purchase.py)。

## 6.3GA 含税改造实战

[存量分级审批](../05-实施交付/已运行流程的变更.md#分级审批存量单据的含税改造)串联 `model.impact`、`process.describe` 和 `form.describe`，通过计划更新 BO、表单、流程，新增[含税统计台账](./6.3GA数据窗口建模.md#含税台账与原生合计列)。本轮仅更新 `model.plan`，保持 34 项。附[只读复验脚本](./examples/verify_63_tax_upgrade.py)。

## 6.3GA 变更影响分析

本机现有 **34 项动态工具**。新增 `model_impact`（`model.impact`），原有 33 项定义不变。传 `boName` 和可选 `fieldName` 查询所属应用的相关表单、脚本、流程版本和窗口。`coverage` 说明读取范围和限制，[金额变更示例](../01-建模/建模总则与MCP工作流.md#63ga-修改前按-bo-反查影响)及[只读复验](./examples/verify_63_model_impact.py)区分实际配置、未解析项和待核实线索。

## 6.3GA 只读表单说明

表单说明上线时共 **33 项动态工具**。新增 [describe_form](./6.3GA表单事件与权限建模.md#只读理解已有表单)（`form.describe`），可按表单 ID 读取 PC 布局、主子表组件、映射、规则和事件。传具体流程定义 ID 可附带节点权限对照。见[28 组只读复验](./examples/verify_63_form_describe.py)。以下各专题保留各轮实测数量。

## 6.3GA 只读流程说明

流程说明上线时回读 **32 项动态工具**。新增 `describe_process`（`process.describe`），其余 31 项工具定义未变。给定具体 `processDefId` 后可查看审批路径、人员规则、表单及字段权限、菜单和退回范围、事件类及版本状态。[阅读顺序与四类实际告警](../01-建模/流程/流程模型基础.md#63ga-只读理解已有流程) · [只读复验](./examples/verify_63_process_describe.py)。下列专题数量按各轮实测保留。

## 6.3GA 流程版本与审批节点

[已有分级流程局部修改](../05-实施交付/已运行流程的变更.md#调整已有加审门槛和退回菜单)使用 `model.plan` 的 `updateApprovalTiers`，按任务定义 ID 调整下限、固定人员和退回菜单。现场已改为 20 万与 100 万。保留原 29 个元素，11 笔中 10 笔自然办结，1 笔故障反例管理终止。见[只读复验](./examples/verify_63_tier_update.py)。

首次[存量草稿按金额逐级加审](../05-实施交付/已运行流程的变更.md#按金额逐级加审)通过 `model.plan` 的 `insertApproval.amountField` 和 `tiers` 生成排他分流与汇聚。10 万元起合规复核，50 万元起再交总经理。8 笔原单、33 条签名记录，见[只读复验](./examples/verify_63_amount_tiers.py)。仅更新 `model.plan`，本机仍为 31 项。

2026-12-16 本机回读 **31 项动态工具**（该条为当时的历史快照）。新增 `list_process_versions`、`create_process_draft`，扩展 `model_plan` 的 `insertApproval`。从 V2 复制 V4，增加只读合规复核，V2 继续运行。[最小参数、开发台双入口和验收证据](../05-实施交付/已运行流程的变更.md#从运行版复制草稿并插入审批)。以下各专题中的工具数量按当时实测保留。

## 6.3GA 采购跨流程联动

[原生字典多选与子表回填](./6.3GA采购跨流程联动与额度核对.md#经办人在付款表单多选验收单)使用独立草稿验证。`.venv/bin/python examples/verify_63_receipt_selection.py --live` 可只读回查 10 张终态表单，原单选工具契约保持不变。

[申请、订单、验收、付款申请](./6.3GA采购跨流程联动与额度核对.md)使用 4 个流程、1 张共享表单和 4 个流程视图。在本目录执行 `.venv/bin/python examples/verify_63_purchase.py --trace P1` 可查合并付款来源。测试应用的下发和核额命令仅限管理员，MCP 工具仍为 29 项。

## 6.3GA 子流程并发与立项台账隔离

在本目录运行 `.venv/bin/python examples/verify_63_budget.py --recovery` 可只读复验[六个中断点](../02-流程引擎/事务与并发.md#应用重载后恢复总分总预算)的 16 笔终态和 32 条意见。常规包保留定向核对方法，已移除临时启动监听。

复用 `task.complete`，工具仍为 29 项。见[并发汇总与单次唤醒](../02-流程引擎/事务与并发.md)、[立项台账局部事件修复](../03-扩展开发/后端/流程全局事件监听器.md#63ga-立项台账改为流程局部事件)。在本目录运行 `.venv/bin/python examples/verify_63_budget.py --concurrency` 可只读核对留存模型及 10 个实例。

## 6.3GA 信号等待期间撤销

`process.revoke` 接受当前唯一人工待办或与本实例关联的唯一信号订阅 ID，仍检查原发起人、活动状态与平台权限。独立子实例的处置见[子预算终止补发与总计划撤销联动](./6.3GA总分总预算与中断信号.md#子预算终止补发与总计划撤销联动)。本轮仅更新 `process.revoke` 发布说明，仍为 29 项。

## 6.3GA 总分总与信号等待

6.3GA [集团退回重编与部分重新下发](./6.3GA总分总预算与中断信号.md#集团退回重编与部分重新下发)已验证排他路径内的二次信号等待。工具仍为 29 项，定向更新 `model.plan`，见[重编建模样本](./examples/63-budget-revision-model.json)。

`model.plan` 在主线或第一层排他路径的人工任务之间支持 `{"title":"等待全部核定","signalWait":{"name":"MCP63_BUDGET_DONE"}}`。`process.status.get` 的管理员历史查询补充了信号等待与关联状态。`process.start.grant` 按差集追加启动权限。仍为 29 项工具，未开放通用发信号接口。见[6.3GA 年度预算实测](./6.3GA总分总预算与中断信号.md)及[模型输入](./examples/63-budget-model.json)。

## 6.3GA 排他、包容和嵌套网关

`model.plan` 已支持 `menuActions` 及在排他、包容路径内再放一层条件网关。菜单按当前节点 ID 绑定，包容汇聚自动设置唯一默认出口。共 29 项工具，仅更新 `model.plan` 的发布定义。见[金额、菜单与两层条件网关](../01-建模/流程/分支与网关.md#63ga-金额菜单与两层条件网关)、[条件网关选路与汇聚](../02-流程引擎/流转控制.md#条件网关选路与汇聚)和[可复建的输入](./examples/63-conditional-gateway-model.json)。

## 6.3GA 并行网关与分支退回

`model.plan` 在 `branch.type="parallel"` 下支持各路径独立审批。允许退回起草的路径节点加 `branchReturn:"start"`。生成器按当前模型绑定其他路径的任务和汇聚入线。工具仍为 29 项。本轮只更新 `model.plan` 的发布定义。见[并行网关建模](../01-建模/流程/分支与网关.md#63ga-并行分支与退回起草)和[并行分支的汇聚与退回](../02-流程引擎/流转控制.md#并行分支的汇聚与退回)。

## 6.3GA 多人审批和认领

本机 `MCP_MODELING_V1` 已回读 **29 项**。`model.plan` 支持个人抢先接收 `firstReceive`、并签退回 `parallelReturn` 和角色共享 `claimRole`。`task.list.mine` 可选 `includeClaimable:true`，`task.claim` 负责接收、认领与交回。`process.status.get` 的管理员历史查询同时返回活动任务归属。见[18 笔实测与复验](../02-流程引擎/任务分配与认领.md)及[建模样本](./examples/63-multi-approval-model.json)。

## 6.3GA 转办、委托和加减签

`task.collaborate` 处理本人直接待办，`task.list.mine` 可按需包含代理任务。见[节点建模](../01-建模/流程/流程按钮.md#63ga-协办开关)、[运行与复验](../02-流程引擎/流转控制.md#转办委托与加减签)。

## 6.3GA 收回与撤销

本阶段新增 `task.undo`、`process.revoke`，升级 `model.plan`、`task.complete` 和 `process.status.get`。当前流程的局部事件、终止菜单、调用参数和十笔只读复验见[流转控制](../02-流程引擎/流转控制.md#收回撤销与终止)。

## 6.3GA PC 表单脚本、布局与权限

2026-12-14 已在本机 6.3GA 完善 FORM UPDATE。用 `scriptPatch` 增量维护当前模板中的约定函数和字段事件，用 `layoutRows` 调整标准主表，流程节点 `formPermissions` 控制整表修改及子表增删。两笔费用单均办结，真实页面回看共四条审批记录。见[6.3GA 表单事件与权限建模](./6.3GA表单事件与权限建模.md)。

双子表案例见[6.3GA 费用分摊与双子表核对](./6.3GA费用分摊与双子表核对.md)。顶部保存、子表单独保存与已保存行删除有不同的写入时机，验收时要分别重开核对。

6.3GA 人工节点可用 `tasks[].executionListeners` 绑定 `TASK_BEFORE_COMPLETE`，示例见[服务端金额核对与节点拦截](./6.3GA费用分摊服务端校验.md)。

`fieldAccess` 按节点列出可编辑和隐藏字段，`FORM_GRID_FILTER` 与 `FORM_BEFORE_SAVE` 分别控制已核定行显示与提交。见[6.3GA 字段权限与逐行核定](./6.3GA字段权限与逐行核定.md)。

6.3GA 的 `BO.fields[].addressPicker` 支持人员和部门的单选、多选、默认值以及文本回填，`PROCESS.tasks[].route.type=formUser` 从主表单选人员字段取 UID。见[人员部门选择与表单路由](./6.3GA人员部门选择与表单路由.md)。

本机 6.3GA 支持 `form_attachment_sample`。通用建模用 BO 的 `fields[].attachment`，样例工具仅核对指定测试流程，见[主子表附件建模与核验](./6.3GA主子表附件建模与核验.md)。

6.3GA 在 `model.plan` 的 BO `fields[].choice` 中配置选项来源和父子级联。见[选项与级联建模](./6.3GA选项组件与级联建模.md)。

6.3GA 的 `FORM UPDATE` 支持 `rulePatch.add`。优先用[原生规则和计算公式](./6.3GA表单事件与权限建模.md#原生规则与计算公式)处理条件联动及主子表汇总。

已有 BO 新增列后，`FORM UPDATE` 传 `addFields` 和完整 `layoutRows` 原位放入标准 PC 控件。见[采购改造及回退](../05-实施交付/6.3GA存量采购模型改造与回退.md)和[只读复验脚本](./examples/verify_63_purchase_upgrade.py)。

单一等值条件控制多个字段时，可用 [behaviorPatch](./6.3GA表单事件与权限建模.md#采购类型条件联动) 同时生成设计器原生显隐、必填、只读规则。显式 `clear` 才补切换清空事件。只读复验命令为 `.venv/bin/python examples/verify_63_behavior.py --live`。

6.3GA 已扩展 `form.source` 的新增子表分页参数和 `model.plan` 的节点复制、Excel 导入导出开关。见[分页明细和办理拦截案例](./6.3GA表单事件与权限建模.md#子表复制excel-与分页)。

## 7 平台基线

2026-12-02 的 7 平台验收环境为 `${AWS7_HOME}`，Java权威工程切换到知识库 `通用脚手架/aws7`。本机7 HTTP根地址为 `http://localhost:8088`（不带 `/portal`）。6.3GA的工具数量、路径和验收记录保留为历史/版本专用事实，不能当作7当前状态。

按 [7平台完善计划](./7平台完善计划.md) 依次执行，当前实际契约与验收写入 [7平台差异与适配](./7平台差异与适配.md)。阶段0/1核心运行、阶段2应用生命周期、阶段3主子表、阶段4字典及阶段5台账/流程视图基础链已验收：阶段6最小测试组织也已验收，7平台当前 `MCP_TEST_V1` 共39项工具。阶段2新增7项应用工具，原12项定义逐项比对不变；阶段3只定向完善model.plan契约，原18项定义不变；普通账号主子表数据保存、规则/脚本及两级流程已完成实测，详见[7平台表单与主子表](./7平台表单与主子表.md)。阶段4新增4项字典工具，原19项定义不变，详见[7平台基础字典与网格字典](./7平台基础字典与网格字典.md)。阶段5复用建模工具完善DW契约，工具仍23项，见[7平台台账与数据视图](./7平台台账与数据视图.md)。阶段6新增3项独立组织创建工具，原23项定义不变，见[7平台最小测试组织](./7平台最小测试组织.md)。阶段7总分总预算基础链已验收，工具仍26项；model.plan补信号等待/局部Java事件及BO增量保存保护，详见[7总分总专题](./7平台总分总业务案例.md)。阶段8单点本机契约/入口和模板编译已完成，真实IdP待联调，见[7单点专题](./7平台第三方单点.md)。阶段8的26项定义不变；阶段9新增3项管理员只读诊断工具，阶段9验收时为29项，见[7日志线程专题](./7平台日志与线程定位.md)。P1-2随后新增 `task.claim` 和 `task.collaborate`，随后增加 `process.describe` 和 `form.describe`，当前为35项。阶段10合规/观测本机契约和隔离验证也已补齐，见[7合规与观测专题](./7平台合规扩展与可选观测.md)；未部署审计拦截或javaagent。0～10项基线后转入实际案例完善，真实IdP/机构字段/在线观测缺口保留。不会将6.3GA的24项能力当作7的现状。

2026-12-08新增[7平台纯远程操作与排错](./7平台纯远程操作与排错.md)：远程7.2.1.0725接入、空工具集初始化、Gradle上传/远端制品核对、流程删除超时及缓存不一致。远程发布版为`MCP_MODELING_V1`，与本机`MCP_TEST_V1`分别记录。

## 文档地图

Agent 按任务选文档，不要通读全部：

| 你要做什么 | 读哪份 |
|---|---|
| 接手远程7平台、部署验证或处理写入超时 | [纯远程操作与排错](./7平台纯远程操作与排错.md)：登录/地址、配置迁移、制品验证、删除结果未知与文件/缓存核对 |
| 当前7平台进度、已验证契约与复现 | [7平台适配记录](./7平台差异与适配.md)：阶段0/1核心案例、阶段2应用工具、权限/版本边界；[运行验收脚本](./examples/verify_7_runtime.py)需显式--run，不发布流程运行版 |
| 在7平台建表单、主子表及配置页面脚本/规则 | [7平台表单与主子表](./7平台表单与主子表.md)：最小参数、增量更新、真实BO数据、页面及审批闭环；[保留案例回读脚本](./examples/verify_7_forms.py) |
| 在7平台维护基础选项、配置网格单行回填 | [7平台字典专题](./7平台基础字典与网格字典.md)：4项新工具、应用依赖、BO共享配置、JSON设计器及真实保存；[保留案例回读脚本](./examples/verify_7_dictionaries.py) |
| 在7平台建台账/流程视图、更新列/排序/筛选 | [7平台台账与数据视图](./7平台台账与数据视图.md)：DW最小参数、JSON保存、真实分页和只读单据跳转；[案例回读脚本](./examples/verify_7_views.py) |
| **刚接到需求，要决定怎么做** | **[需求到模型映射.md](需求到模型映射.md)** ← 决策入口 |
| **准备上线，排查稳定性/性能风险** | **[上线前稳定性与性能排查](../05-实施交付/上线前稳定性与性能排查.md)**：代码＋模型配置＋SQL 触发链；包含覆盖盲区、操作分级和报告模板，不等于已有全量扫描工具 |
| 7审计合规/注解观测 | [7合规与观测](./7平台合规扩展与可选观测.md)：新审计Vue/DTO/cmd监听边界、32项合成检查、JDK17 Agent隔离兼容；实际改造未部署 |
| 7旧数值组件配置兼容、独立cmd响应补丁 | [7平台优化应用](../通用脚手架/aws7/com.awspaas.user.apps.fix.aws7/README.md)：原生表单JSON默认值补齐、独立安装/停启和回退，7.2.1.0725已测；不新增MCP工具 |
| 7平台日志/线程排查 | [7日志线程专题](./7平台日志与线程定位.md)：原生JSON日志、SLA与有限JMX锁拥有者快照；三个管理员只读工具及复验脚本 |
| 第三方系统浏览器单点接入 | [7平台单点](./7平台第三方单点.md)：Spring入口、ssoByCookie、Cookie别名、未部署模板和复验；[6.3GA单点](../04-集成与数据/单点登录.md)保留历史契约。与后台SID引导分开，真实IdP待联调 |
| 新建、重启、分发、安装/升级应用 | [6.3GA 应用生命周期](../01-建模/应用/应用生命周期建模.md)：7 个已发布工具（含状态与包上传）、最小参数、默认启动、分发构建号副作用及实测案例 |
| 需要补充Java代码、确定包层级 | [后端代码组织与命名约定](../03-扩展开发/后端/代码组织与命名约定.md)：`event/controller/job/atform`分类，根包Plugins唯一注册，共享业务按需抽service |
| **建模前，查参数与枚举** | **[参数速查.md](参数速查.md)** ← 参数入口 |
| 建模（建 BO / 表单 / 流程） | 本文件 §[建模能力](#建模能力) |
| 产品审计页增加安全级、筛选等机构要求 | [审计合规](../08-审计合规/README.md)：cmd 监听、原生 `level/q.lv` 与独立安全级的区别、查询/导出/权限及失败策略；仅设计与只读取证，未部署、未新增 MCP 工具 |
| 通过请求获取 6.3GA 平台运行日志 | [日志与定位](../06-运维排错/日志与定位.md)：说明主日志命名与集群实例名，先发现文件再通过原生 cmd 和 HTTP 脚本读取；尚未发布为 MCP 日志工具 |
| 排查慢任务、线程阻塞及系统卡死 | [线程与卡死定位](../06-运维排错/线程与卡死定位.md)：原生监控 cmd 原理与限制、SDK/JVM 诊断增强建议，尚未发布为 MCP 线程工具 |
| **报错了，要修复** | **[错误码索引.md](错误码索引.md)** ← 排错入口 |
| 照着一个完整场景做 | [examples/expense-reimbursement.md](examples/expense-reimbursement.md) |
| **验证边界：agent 该做到哪一步** | 本文件 §[最小验证闭环](#建模能力) ← **先读这条再动手** |
| 发起实例、办理任务和核对审批记录 | 本文件的[运行态工具表](#建模能力)及[审批记录要求](../02-流程引擎/实例生命周期.md#53-审批记录) |
| 查底层 cmd 与实测陷阱 | [平台建模cmd清单.md](../01-建模/平台建模cmd清单.md) |
| **在 6.3GA 上跑（版本差异）** | **[6.3GA差异与适配.md](6.3GA差异与适配.md)** ← 6.3 必读 |
| 在 6.3GA 建普通报表或流程视图 | [数据窗口 MCP 建模](6.3GA数据窗口建模.md) |
| 在 6.3GA 新建基础字典并配置表单数据源 | [基础字典建模](../01-建模/数据/数据字典.md) |
| 在 6.3GA 配置 SQL 网格字典和选中行回填 | [网格字典 MCP 建模](../01-建模/表单/网格字典建模.md#使用-mcp-配置) |
| 选择 Java 事件的挂载位置 | [业务事件的选型优先级](../01-建模/流程/流程事件监听器配置.md#0-业务事件的选型优先级)：具体业务绑定节点或流程，全局插件用于平台公共能力 |
| 搞清引擎行为 | [实例生命周期.md](../02-流程引擎/实例生命周期.md) |

**标准建模路径**：

```text
需求到模型映射  →  参数速查  →  plan/validate/apply(mode=DRAFT)  →  discover 回读校验
                                                      ↓ 出错              ↓ 需要验运行
                                                  错误码索引      grant → instance.start → task.complete
                                                                    （设计态，无需发布）
```

> 🔴 **agent 用设计态跑流程就够了，是否切成运行状态由用户决定。**
> **跑实例 ≠ 发布**：设计态（`versionStatus=0`）就能完整跑通实例；
> 发布只影响「是否对外作为运行版可见/可发起」，属用户决策。
> 完整边界见 [6.3GA差异与适配.md §5.19](6.3GA差异与适配.md)。

## 两条前置纪律

动手之前先过这两条。它们都是**已经造成返工**的教训，共同点是
「事前 5 分钟能避免，事后几十分钟才查清」。

### ① 动手前先搜已有文档

```bash
grep -rn "关键词" --include="*.md" .
```

不要「看现象 → 反推 → 写代码」。本库已有大量实测结论，
**反推容易得到一个错误但自洽的答案**，还会覆盖掉文档里正确的做法。

**已发生**：用 `%uXXXX` 写按钮文案（[审核菜单.md](../01-建模/流程/审核菜单.md) 早写明要用 JSON 转义），
以及擅自改 `engineType` 导致流程不可修复。详见
[建模总则 §5.0](../01-建模/建模总则与MCP工作流.md)。

**冲突处理**：搜到的结论与自己的判断矛盾 → **以文档为准**，
除非能在平台上复现出相反证据。有冲突就补充文档，不要默默照自己的来。

### ② 不信任 API 返回值，读磁盘

API 读回的值可能经过归一化，**不等于真实存储**。

| 要验证 | ❌ 不可只信 | ✅ 真实落点 |
|---|---|---|
| 流程定义 | `DEFINE_DATA_JSON` | `repository/process/{id}/{id}.bpmn` |
| 表单定义 | `GETJSON` | `repository/form/_{id}/{id}.xml` |
| 版本状态 | 返回值 `result` | `VERSION_MANAGER_DATA_JSON` |
| 实例已启动 | `state` | `getControlState()` |

**典型**：`AWSProperties` 里看到 `"actionName":"%u63D0%u4EA4"`，
照它反推写入格式，写出来就是字面量。磁盘 BPMN 里其实是真中文 `"提交"`。

几何/渲染类结果（画布、连线、颜色）**必须截图确认**——数据全对但画面空白的
情况真实发生过多次。

> ⚠️ **写参数前先查 [参数速查](参数速查.md)**。示例里只会出现个别取值，
> 不等于全集（例如 `columnType` 有 6 种，示例只用了 2 种）。
>
> ⚠️ **报错时先查 [错误码索引](错误码索引.md)**。平台报错文案与真实原因
> 常常毫无字面关联（例如「NoneStartEvent事件定义是必须的」实际是定义缓存未预热）。

## 一键启动

依赖 Python 3.11+ 和 [uv](https://docs.astral.sh/uv/)。首次启动会自动安装依赖：

```bash
cd mcp
./start.sh
```

Windows PowerShell 或 CMD：

```bat
cd mcp
start.bat
```

按提示输入 BPM 实例地址前缀，例如：

```text
https://aws.example.com
```

启动后：

```text
MCP Endpoint: http://127.0.0.1:8000/mcp
Health Check: http://127.0.0.1:8000/health
```

也可以完全使用环境变量：

```bash
AWS_MCP_GATEWAY_URL=https://aws.example.com \
AWS_MCP_SID="$BPM_SID_FROM_SECURE_ENV" ./start.sh
```

## 工作方式

1. 启动时调用 BPM `capabilities` cmd 获取能力清单。
2. 每条启用的配置转换成一个独立 MCP Tool，而不是暴露一个万能方法。
3. AI 调用工具后，MCP Server 把工具名映射回固定的 `actionCode`，调用 BPM `execute` cmd。
4. 默认每 30 秒重新读取配置；能力变化后发送 `notifications/tools/list_changed`。
5. AWS 也可以调用 `POST /admin/reload` 立即触发刷新。
6. 刷新失败时保留上一版有效工具，避免一次错误配置清空服务。

始终额外发布只读工具 `aws_gateway_status`，用于检查连接状态、能力版本和工具数量。

## 应用生命周期能力（7平台）

[7 新建应用时关联开发小组](./7平台应用生命周期.md#新建应用时关联开发小组)支持 `developerTeamId`，仅新增应用可自动关联。见[只读复验](./examples/verify_7_developer_team.py)。

2026-12-02已部署并发布同名的7项 `app_get/app_create/app_restart/app_distribute/app_upload_package/app_install/app_upgrade`，当时7平台共19项工具，原12项定义不变。必须使用7的根地址、原生命令与返回契约，不能照搬6.3GA接口。

最小参数、新建默认值、异步分发、包摘要/版本校验、startAfter、700KiB直接上传/50MiB读取上限、单节点边界及实际案例见 [7平台应用生命周期](./7平台应用生命周期.md)。 应用生命周期源码另含受限的`app.plugin_listener.get/set`配置入口，需管理员、Compare-and-set和显式确认；在线发布/验收状态见该专题。可复用 [完整测试案例](./examples/verify_7_app_lifecycle.py) 必须显式--run，只处理新建的保留前缀测试应用，含临时卸载重装，不是生产巡检。

## 应用生命周期能力（6.3GA）

2026-12-01 已部署并发布 `app_get`、`app_create`、`app_restart`、`app_distribute`、`app_upload_package`、`app_install`、`app_upgrade`，原有 17 项保留，本机共 24 项。客户端刷新 capabilities/tools 后可见。

新建最少 `appId + name`；重启/分发最少 `appId`；安装/升级先准备 `.app` 包，再传 `appId + sha256`，默认完成后启动。所有操作需管理员会话；拒绝经工具修改 MCP 自身及父应用。分发会递增构建号；安装/升级超时先回读状态，不盲目重试。

MCP 包上传上限 700KiB（适配现有 payload 限制），较大包先从原生控制台上传；服务端待处理包核验上限 50MiB，大包/跨节点未专项实测。完整命令、入参、结果与已验证边界见 [应用生命周期建模](../01-建模/应用/应用生命周期建模.md)，本地文件调用见 [app_lifecycle.py](examples/app_lifecycle.py)。这组应用操作不改变“业务流程是否发布运行版由用户决定”的原有边界。

## 建模能力

6.3GA 还支持 `modelType=DW`。普通报表只需 `formId`，流程视图只需 `processDefId`，已有子视图可凭 `modelId` 更新列、筛选或排序。默认值、创建和回读约定见 [数据窗口 MCP 建模](6.3GA数据窗口建模.md)。

### 真实业务流程落地能力（2026-11-11 实测）

结论先说：**BO 和 FORM 可以用最小入参直接落地；PROCESS 的最小入参只能建出空壳，
要落地真实业务必须传完整 `define`。**

| 层 | 最小入参 | 说明 |
|---|---|---|
| BO | `{appId, name, title, fields[]}` | 字段属性自动补齐 |
| FORM | `{appId, title, boName, fields[]}` | 控件与布局自动生成 |
| PROCESS | **`{appId, title, tasks[]}`** | 见下节；自动生成泳道/坐标/连线/业务属性 |

#### PROCESS：`tasks[]` 业务级最小入参

调用方只写业务意图，其余全部自动生成：

```jsonc
{
  "modelType": "PROCESS", "modelId": "<新建的 processDefId>",
  "operation": "CREATE", "mode": "PUBLISH",
  "desiredContent": {
    "appId": "com.example.app",
    "title": "费用报销",
    "formId": "caf6a651-...",          // 可选：绑到所有节点
    "categoryName": "默认",             // 可选
    "layout": "horizontal",            // 可选：horizontal(默认) / vertical
    "tasks": [
      {"title": "起草",     "route": {"type": "creator"}},
      {"title": "部门审批", "route": {"type": "deptLeader"}},
      {"title": "业务审批", "route": {"type": "fixedUsers", "users": ["admin"]}},
      {"title": "归档"}
    ]
  }
}
```

**自动生成的内容**：

| 项 | 生成规则 |
|---|---|
| 图结构 | `开始 → 各任务 → 结束`；`horizontal` 横向直线、`vertical` 自上而下 |
| 泳道 | `horizontal`：每个任务一条，等宽横向排列；`vertical`：**不生成**泳池泳道 |
| 坐标 | 全部节点共轴（横向同 `y`，竖向同 `x`），等距分布 |
| 连线 | 相邻直连，**全部水平/垂直**（0 斜线、0 交叉） |
| 出入边 | 回填 `incoming`/`outgoing` |
| 审核菜单 | 默认「同意」，末节点只有同意；中间节点加「不同意」 |
| 审批方式 | `sequential=-1`、`completionCondition=1.0` |
| 分组 | 总是分配**独立** `processGroupId` |

**任务级可选字段**：

| 字段 | 取值 | 作用 |
|---|---|---|
| `title` | string | 节点标题，**必填** |
| `route` | `{type, users[]}` | 谁来办，见下 |
| `sign` | `parallel` / `sequential` | 并签 / 串签，省略=单人 |
| `loopCardinality` | int | 普通节点默认 1，6.3GA 固定串并签示例显式传 `-1` |
| `completionCondition` | (0,1] | 任务完成率，仅并签有意义，默认 1.0 |
| `formId` | string | 该节点绑定的表单（覆盖流程级） |
| `completeLabel` | string | 办理按钮文案，默认「办理」 |
| `branch` | `{type, label, paths[]}` | 在本节点**之后**插入分支。6.3GA 的 `parallel` 至少 2 条，其他类型至少 1 条 |
| `commentModels` / `fieldPermissions` | array | 审核菜单 / 字段权限 |

**`route.type`**：`any`（默认）/ `creator`（申请人）/ `deptLeader`（申请人部门主管）/
`fixedUsers`（`users` 传非空账号数组）。6.3GA 另支持 `formUser` 和 `claimRole`，见[路由速查](./参数速查.md#6-参与者路由)。

**`mode`**：`DRAFT`（默认）或 `PUBLISH`（保存后发布为运行版）。

#### 串签 / 并签（`sign`）

```jsonc
{"title":"会签审批", "sign":"parallel", "loopCardinality":-1, "completionCondition":0.6,
 "route":{"type":"fixedUsers", "users":["a","b","c"]}}

{"title":"串签审批", "sign":"sequential", "loopCardinality":-1,
 "route":{"type":"fixedUsers", "users":["c","a","b"]}}
```

6.3.GA.0808 三人 60% 需两人完成，四人 50% 需三人。任一人完成用 `0.01`，只要求先接单用 `firstReceive:true`，单条共享待办用 `claimRole`。见[比例对照](../02-流程引擎/任务分配与认领.md#并签比例怎么计算)。

对应的平台字段：`sequential` 是 **int** —— `parallel`→`1`、`sequential`→`0`、省略→`-1`。

#### 条件分支（`branch`）

分支挂在**任务上**，表示「该任务办完后分流」，自动生成
`分流网关 → 各路径 → 汇聚网关`。

```jsonc
{
  "title": "审批",
  "branch": {
    "type": "exclusive",            // exclusive 择一 / inclusive 择多 / parallel 全走
    "label": "按金额分流",           // 可选，分支泳道名
    "paths": [
      {
        "label": "小额",            // 连线文字
        "condition": {              // 不传 = 无条件
          "scope": "BO_DATA",       // 数据来源
          "boName": "BO_EU_LEAVE",  // scope=BO_DATA 时必填
          "field": "DAYS",          // 字段名
          "op": "<",                // = <> like notlike isnull isnotnull
          "value": "3"
        },
        "tasks": [{"title": "主管审批", "route": {"type": "deptLeader"}}]
      },
      {
        "label": "大额",
        "condition": {"scope": "BO_DATA", "boName": "BO_EU_LEAVE",
                      "field": "DAYS", "op": ">=", "value": "3"},
        "tasks": [{"title": "总监审批", "route": {"type": "fixedUsers", "users": ["admin"]}}]
      }
    ]
  }
}
```

`condition.scope` 四种来源：

| scope | 含义 | 必填 |
|---|---|---|
| `BO_DATA` | 按表单/BO 字段值 | `boName` + `field` |
| `PROCESS_INST_DATA` | 按流程上下文（申请人） | `field`，如 `UID`/`UDEPART`/`UPOSITIONLAYERNAME` |
| `TASK_INST_DATA` | 按本节点办理人 | 同上 |
| `USER_COMMENT` | 按点了哪个按钮 | 6.3GA 的 `field` 引用当前任务的 `menuActions` 名称，`op` 可省略，固定为 `select` |

> ⚠️ `BO_DATA` 引用的 `boName`/`field` **必须真实存在**，否则平台报
> 「连线表达式设置了业务参数，该字段被删除了」。

**生成的拓扑**（以两条路径为例）：

```text
起草 → 审批 → [分流] ─┬→ 主管审批 ─┐
                      └→ 总监审批 ─┴→ [汇聚] → 归档
```

全部连线**正交**（横/竖），分支路径围绕主轴上下对称展开，无斜线、无交叉。

##### 布局方向（`layout`）

`desiredContent.layout` 控制整张图的走向，默认 `horizontal`。

| 值 | 走向 | 泳池泳道 | 分支展开 |
|---|---|---|---|
| `horizontal`（默认） | 阶段沿 x 排列，主干水平 | 生成，每阶段一条横向泳道 | 上下 |
| `vertical` | 阶段沿 y 排列，自上而下 | **不生成** | 左右 |

```jsonc
{
  "title": "请假审批",
  "layout": "vertical",
  "tasks": [ /* ... */ ]
}
```

竖向时的形态：

```text
      (开始)
         ↓
       起草
         ↓
      部门审批
         ↓
      ◇ 分流 ◇
    ↙          ↘
「3天以内」   「超过3天」
    ↓            ↓
  主管审批     总监审批
      ↘        ↙
      ◇ 汇聚 ◇
         ↓
       归档
         ↓
      (结束)
```

两种方向都保证**0 斜线**，差异只在坐标系：

- `horizontal`：主轴是 `y`，阶段沿 `x` 递增，分支节点共享主线 `y`
- `vertical`：主轴是 `x`，阶段沿 `y` 递增，分支节点共享主线 `x`

> 竖向**不生成泳池/泳道**；需要泳道时用 `horizontal`。

##### 默认出线（`default`）

排他/包容网关可以指定一条「默认出线」：所有条件都不满足时走它。
平台的记法是网关元素上的 `defaultLine` 指向某条连线的 `id`。

```jsonc
{
  "label": "其他情况",
  "default": true,                    // 该路径作为默认出线
  "condition": {"scope": "BO_DATA", "boName": "BO_EU_LEAVE",
                "field": "DAYS", "op": ">", "value": "3"},
  "tasks": [{"title": "总监审批"}]
}
```

**`default` 与 `condition` 不冲突**：`defaultLine` 只是网关上指向某条线的指针，
被指向的线照常携带条件与连线文字，条件同样参与判断。

规则按出线条数区分：

| 出线条数 | 行为 |
|---|---|
| **1 条** | **自动强制**设为默认。单条出线若带条件且未命中，流程会永久停在网关——这是平台约束，无需声明 |
| **多条** | 只看 `paths[].default`。**不指定就不设置**，走哪条由业务规则决定，生成器不猜也不自动挑 |

> 即：单条出线的默认是**兜底修复**，多条出线的默认是**业务语义**，两者不该混为一谈。
> 多条出线需要兜底时，由调用方在对应 path 上写 `"default": true`。

> 传**完整 `define`** 仍然支持（`desiredContent.define` 或直接把 define 当入参），
> 适用于三层网关等 `tasks[]` 尚未覆盖的场景，需单独验证。

⚠️ 手工构造 `define` 有四个**静默失败**陷阱（URL 编码、必填键、值类型、
`routeType` 用完整类名），详见
[平台建模cmd清单 §7.9 F7/F9](../01-建模/平台建模cmd清单.md)。
用 `tasks[]` 可以完全绕开这些坑。

已实现的建模工具：

| actionCode | 工具名 | 能力 | 是否写入 |
|---|---|---|---|
| `model.list` | `model_list` | 列出 BO / FORM / PROCESS 模型，6.3GA 另支持 DW 子视图 | 否 |
| `model.impact` | `model_impact` | 6.3GA / 7 管理员按 BO 或单字段查应用内依赖及在途数量 | 否 |
| `model.discover` | `model_discover` | 读取完整快照与基线校验和 | 否 |
| `form.describe` | `describe_form` | 6.3GA / 7 管理员读取 PC 布局、主子表组件、规则、脚本和指定版本的节点权限 | 否 |
| `process.describe` | `describe_process` | 6.3GA / 7 管理员只读理解已有流程，含静态路径、配置与诊断 | 否 |
| `model.plan` | `model_plan` | 生成变更计划并落库；FORM 额外返回 `joint` 联合计划 | 只写计划表 |
| `model.validate` | `model_validate` | 重读基线并校验计划 | 只写计划表 |
| `model.apply` | `model_apply` | 按计划写入 **FORM / BO / PROCESS** 并核对结果，6.3GA 可新建和原位更新 DW | **是** |

6.3GA 扩展工具 `form_configure_grid_dictionary`（`form.grid_dictionary.configure`）默认单选回填主表。加 `multiple=true`、`targetGrid`、`uniqueField` 后，支持[多选追加 Ajax 子表并去重](../01-建模/表单/网格字典建模.md#mcp-多选回填-ajax-子表)，仅用于使用者均可读的目录。必填 `formDefId`、`fieldName`、`sourceBo` 和 `columns`。工具按 BO 元数据生成查询，保存后分别回读字典和 BO 字段。调用示例及默认值见[网格字典建模](../01-建模/表单/网格字典建模.md#使用-mcp-配置)。

**运行态工具**（2026-11-13 实测闭环）：

> ⚠️ 这组工具里**只有「发布」不属于 agent**。agent 的验证边界是
> **建模（DRAFT）+ 设计态跑通**：`versionStatus=0` 就能 `grant → instance.start →
> task.complete` 跑完，不需要发布。**是否把流程切成运行版由用户决定**（§5.19）。
>
> 换句话说：**跑实例 ≠ 发布**。别把这一组当成「只有用户才能碰」——那样会以为
> 验证流程必须发布，从而被迫动用户的状态。

| actionCode | 工具名 | 能力 | 是否写入 |
|---|---|---|---|
| `process.version.list` | `list_process_versions` | 6.3GA / 7 管理员查询运行版、草稿和最高版本号，7 另列逐版未办结数 | 否 |
| `process.version.create_draft` | `create_process_draft` | 7 管理员[复制主次版本草稿](../05-实施交付/已运行流程的变更.md#7-平台流程版本与草稿复制)。6.3GA 管理员[从当前运行版复制设计草稿](../05-实施交付/已运行流程的变更.md#从运行版复制草稿并插入审批)，已有草稿则拒绝 | 是 |
| `process.start.grant` | `grant_start_permission` | 授予流程启动权限，多版本先查谱系权限及实际入口 | 是 |
| `process.start.check` | `check_start_permission` | 7 查输入定义权限和 SDK 选版，见[7 启动选版不一致排错](../05-实施交付/已运行流程的变更.md#7-启动选版不一致排错)。6.3GA 按谱系查启动权限，另返回指定版本状态、直接授权和运行定义 ID。见[多版本实测](../05-实施交付/已运行流程的变更.md#新建入口和权限诊断) | 否 |
| `instance.start` | `start_process_instance` | 7 在创建前核对 SDK 选版，成功后返回实际定义、实例 ID 和当前待办 | **是** |
| `task.complete` | `complete_task` | 按审核菜单办理并回读新待办。6.3GA 支持已配置的退回动作 | **是** |
| `task.list.mine` | `list_my_tasks` | 查本人待办，6.3GA 可按需传 `includeDelegated:true` 或 `includeClaimable:true` | 否 |
| `task.claim` | `claim_task` | 6.3GA/7 本人接收个人待办，或认领、交回角色共享待办 | **是** |
| `task.collaborate` | `collaborate_task` | 6.3GA / 7 直接待办的转办、加签、加签完毕、收回沟通及并签增减人 | **是** |
| `process.status.get` | `get_process_status` | 查流程实例状态，6.3GA 可选收回资格、活动任务归属、历史任务和正式意见 | 否 |
| `task.undo` | `undo_task` | 6.3GA 收回本人已办任务，撤掉下游待办 | **是** |
| `process.revoke` | `revoke_process` | 6.3GA / 7 发起人撤销重办，支持唯一人工待办或本实例定向信号订阅 | **是** |
| `org.bootstrap` | `org_bootstrap` | **建测试组织**：公司→部门→角色→用户（幂等），`deptLeader` 路由依赖它 | **是** |
| `org.department.create` | `org_create_department` | 6.3GA及本机7 在已有公司或上级部门下新建部门 | 是 |
| `org.role.create` | `org_create_role` | 6.3GA及本机7 在指定分类下新建角色 | 是 |
| `org.user.create` | `org_create_user` | 6.3GA及本机7 在指定部门下新建普通账号并绑定角色 | 是 |

6.3GA和本机7的独立组织写入工具均需要系统管理员会话。7的默认值、原生登录及验收见[7测试组织专题](./7平台最小测试组织.md)。最小入参、默认值及本机验收见[组织架构自举](../01-建模/组织权限/组织架构自举.md#63ga-独立新建工具)。

> 🔴 **建模成功 ≠ 能跑起来**。流程发布（`versionStatus=1`）后普通人仍然启动不了，
> 必须先用 `process.start.grant` 授权。`admin` 是特例，对所有流程都能启动——
> **用 admin 测通不代表业务用户能用**。
>
> 完整的启动链路、两类误导性报错（「没有启动权限」/「NoneStartEvent 事件定义是必须的」）
> 及其真实原因，见 [02-流程引擎/实例生命周期](../02-流程引擎/实例生命周期.md)。

**最小验证闭环**：

```text
① 建模    model.apply(mode=DRAFT)  →  model.discover 回读校验
② 跑通    process.start.grant  →  instance.start  →  task.complete
          （全程保持设计态 versionStatus=0，**不需要发布**）
③ 判定    task.list.mine / process.status.get  ← 确认走到哪个节点、是否 ended
```

> **分支流程要验证「走对了路」**，判据是节点而非结束：
> `task.complete` 返回的 `tasks[].activityDefinitionId` 指向哪条分支的节点，
> 再用 `process.status.get` 确认 `ended=true`（汇聚后收敛到结束）。
> 三条分支的实测样例见
> [6.3GA差异与适配 §5.20](6.3GA差异与适配.md)。
>
> ⚠️ 分支条件读 `BO_DATA` 时，**光启动实例不会走对路**——BO 记录不存在则条件取不到值，
> 一律落 default。必须先写业务数据（见 §5.20.5 的 `P_SAVE_DATA` 契约）。

> ⚠️ **传完整 define（`desiredContent.define`）改流程时，注意 `processProperties` 的缺键。**
> 平台读部分流程属性用 2 参 `optString`，**缺键会静默变成空串**；
> 而回写 `.bpmn` 时又用带默认值的重载补上，于是**磁盘文件和 `discover` 回读都看不出问题**，
> 只有运行时缓存是坏的。最典型的后果是**「流程跟踪」页整页打不开**
> （报 `参数[流程跟踪实现类]是必须的`，症状与根因毫无字面关联）。
>
> `model.apply` 现在会在保存前自动补齐这些键并在 `warnings` 里报告；
> 你自己拼 define 时仍建议显式带上 `trackDiagramType="0"`。
> 用 `process.status.get` 的 `trackDiagramType` 字段可核对运行时真实值。
> 详见 [6.3GA差异与适配 §5.21](6.3GA差异与适配.md)。

> ⚠️ **连线条件里 `itemTitle` 要写 BO 字段的「标题」，不是字段名。**
> 写成字段名（如 `AMOUNT`）时，连线条件弹窗会显示
> 「`[已删除]业务参数：BO_EU_...`」，**但运行照样按该条件路由**——
> 因为引擎读的是 `itemName`。这是「界面看着坏、实际是好的」，
> 别去改一个本来正确的条件。`model.apply` 会按 BO 元数据自动纠正
> `itemTitle`（只改显示名，不动 `itemName`）。
> 详见 [6.3GA差异与适配 §5.22](6.3GA差异与适配.md)。

> 🔴 **agent 用设计态跑流程就够了，是否切换成运行状态由用户决定。**
>
> **关键：跑实例不需要发布。** 实测 `versionStatus=0`（设计态）下
> `grant → instance.start → task.complete` 全程通过，流程始终停在设计态。
> 发布只决定「流程是否作为运行版本对外可见/可发起」，不决定引擎能否执行它。
>
> 挡启动的只有**授权**，不是发布状态：
> 未授权会报 `流程定义[obj_...]没有启动权限`。
>
> 因此 agent 的职责边界是：
>
> | 阶段 | 谁负责 | 判据 |
> |---|---|---|
> | 建模（`DRAFT`） | agent | `APPLIED` / `errors=[]` / `cacheStatus=VERIFIED` |
> | 回读校验 | agent | `model.discover` 的 checksum 与 apply 一致 |
> | 授权 + 起实例 + 办结（**设计态**） | agent | 实例 `state=end`，`versionStatus` 为 `0`，已办理的人工任务有相应审批记录 |
> | **发布为运行版** | **用户决定** | 用户明确要求，agent 不自行判断 |
>
> 注意区分两件事：**跑实例 ≠ 发布**。agent 跑实例是被允许的（设计态即可）；
> agent 不该做的是把流程发布成运行版——那是状态变更，面向最终用户。

6.3GA 顺序人工任务用 `tasks[].returnAction` 建模。办理退回时给 `task.complete` 传审核菜单名 `outcome` 和非空 `comment`。`process.status.get` 可选 `includeComments:true`，由有实例访问权的系统管理员核对正式意见。参见[退回重审与补正直送](../02-流程引擎/流转控制.md)。收回与撤销见[独立工作列表操作](../02-流程引擎/流转控制.md#收回撤销与终止)。加签和转办由 `task.collaborate` 处理。

**审批记录是 6.3GA 与 6.4GA–7.x 共用的验收项。** 6.3GA 后端会先用 `TaskAPI.setComment` 暂存 `outcome` 和 `comment`，再由任务办理提交正式记录。7 平台也已验证先写意见再办理，见[7 表单事件专题](./7平台表单事件与权限建模.md)。验收时按任务实例 ID 核对动作、留言、办理人和时间，留意使用审核菜单作为条件的分支。详见[审批记录要求](../02-流程引擎/实例生命周期.md#53-审批记录)。

6.3GA 带明细的表单按主表字段、明细子表、审批记录排列。模板中子表行放在 `[#Actionsoft]` 所在行之前。见[6.3GA 表单布局规范](6.3GA差异与适配.md#63ga-表单布局规范)。

> ⚠️ 纯程序调用启动流程时，**定义缓存不会被隐式填充**（平台上手工发起则正常，
> 因为打开设计器即填充）。`instance.start` 内部已补上这一步；
> 若自行调用 SDK，需先 `getRepositoryAPI().getProcessDefinition(processDefId)`，
> 否则 `start` 报「参数[NoneStartEvent事件定义]是必须的」。

完整可运行样例见 **[examples/expense-reimbursement.md](examples/expense-reimbursement.md)**：
主表 + 子表 + 带分支流程 + 发起实例的全套参数，含验证清单与常见失败对照。

采用 FORM/BO 联合保存的建模计划中，`model.plan` 对 FORM 返回 `joint`：`baseSnapshots`（FORM + 关联 BO）、`desiredSnapshots`
（BO 带 checksum 与 CREATE/UPDATE）、按 `modelType` 标记的 `changes`、`references`
（`formConfig.boDefId`、`jointSaveRequired`、`deleteImpact`）和 `impact.boStructureChange`。
FORM 侧字段差异以关联 BO 的基线为准（表单驱动 BO，业务字段一一对应），见
[平台建模cmd清单 §6.11](../01-建模/平台建模cmd清单.md)。

6.3GA 按目标回读流程、BO 和表单。保存后若发现字段、绑定或流程设置不一致，`model_apply` 返回 `PARTIAL` 和差异路径。更新 BO 的 `fields` 可只提交本次改动，原字段会合并保留。详见 [6.3GA 建模保存回读](6.3GA差异与适配.md#63ga-建模保存回读)。

6.3GA 的 `FORM UPDATE` 使用已有的表单 ID，可只传 `desiredContent.fields` 中的字段显示标题，或传 `desiredContent.layoutColumns` 调整标准 PC 布局。计划会校验 HTML 模板是否在应用前被改动。见 [6.3GA 表单原位更新](6.3GA差异与适配.md#63ga-表单原位更新)。

`model.apply` 支持 **FORM / BO / PROCESS** 三类，`CREATE`/`UPDATE`/`DELETE` 均可；
`mode` 支持 `DRAFT`（默认，只保存）与 **`PUBLISH`**（保存后发布为运行版，**仅 PROCESS**；
表单/BO 保存即生效，没有发布态，传 PUBLISH 会被拒绝）：

> 🔴 **`mode` 是 plan 的顶层参数，不能写进 `desiredContent`**。写错的话
> apply 照常返回 `APPLIED`，但 `published` 恒为 `false`，**且不报任何错**。

> 🔴 **agent 一律用 `DRAFT`（默认），不自行发布。**
> 流程要不要切成运行状态由用户决定。注意跑实例**不需要**发布——
> 设计态就能跑完整实例（见上文「最小验证闭环」）。

7.1 GA 的表单保存将最小入参展开成设计器 `define`，用调用方会话调用
`CONSOLE_M_FORM_DESIGNER_SAVE`（`formItemId=""`），保存后回读 FORM 与 BO 并更新计划状态。
FORM/BO 都没有 PUBLISH 状态。DELETE 已支持：FORM 走 `CONSOLE_M_FORM_DESIGN_REMOVE`、
BO 走 `CONSOLE_M_BO_DESIGN_REMOVE`、**PROCESS 走 `CONSOLE_M_PROCESS_REMOVE`**。

**流程发布（mode=PUBLISH，仅在用户确认后使用）**

| 动作 | 命令 | 要点 |
|---|---|---|
| 发布 | `VERSION_MANAGER_PUBLISH` | 必须**同时**传 `processDefId` 与 `currentProcessDefId` |
| 回读 | `VERSION_MANAGER_DATA_JSON` | 读 `versionStatus`：`0`=设计，`1`=运行 |

🔴 **该命令返回裸文本，不是 JSON 信封**：成功就是 `流程发布成功` 五个字。
用 `callEnvelope()` 解析会抛 `PLATFORM_BAD_RESPONSE: 平台命令返回非 JSON 对象`，
表现成「发布失败」而流程其实一次都没发出去——**必须用 `callRaw()` 取原文判定**。
发布后会独立回读 `versionStatus`，只有确认变成 `1` 才把 `published` 置为 `true`。

**注意 apply 的「发布」不等于平台 UI 的「迭代新版本」**：apply 是对
**当前 `processDefId`** 保存并置为运行态，不产生新版本条目
（实测：多轮 UPDATE+PUBLISH 后版本列表始终 1 条，`versionNo` 恒为 `1.0`）。

平台的版本迭代模型（`versionId` 稳定 / `processDefId` 每版变）见
[平台建模cmd清单 §7.9 F5](../01-建模/平台建模cmd清单.md)。

**PROCESS 的写入/删除（2026-11-11 实测闭环）**

| 动作 | 命令 | 要点 |
|---|---|---|
| CREATE | `GET_DEFAULT_PROCESS_NODE` → `VALIDATE` → `SAVE(op=new)` | 骨架需 `sourceProcessDefId` 指向同应用现有流程（为空会 NPE） |
| UPDATE | 读基线 define → 合并最小入参 → `SAVE(op=edit)` | 否则 diff 会把整个 `elements` 判成删除 |
| DELETE | `PROCESS_REMOVE(groupId)` | **看 `msg == "删除成功"`，不是 `result:"ok"`**——两种结果都是 `ok` |

三条硬约束（均已实测，否则静默损坏）：
1. `uuid` 必须等于 `processDefId`，否则平台把新 ID 写进 BPMN，产生**删不掉的幽灵记录**；
2. `processGroupId` 必须独立——骨架对同一应用返回固定值，照搬会让流程挤进同组；
3. `groupId` 由平台在保存时改写，删除必须用**回读到的实际值**。

最小入参：`{appId, title, categoryName?, processGroupName?}`；也可传完整
`define`（含 `elements`）直接采用。流程显示名存在
`processProperties.defaultInstanceTitle`，只改顶层 `processName` 不生效。

**删除安全（2026-11-11 事故后加固）**

`PROCESS_REMOVE` 删的是**整个分组**，分组内有别的流程会被一起删且不可恢复。
已加固：

- CREATE 一律分配全新 `processGroupId`，**不继承骨架**（骨架属于既有流程）；
- UPDATE 沿用基线 `groupId`；
- DELETE 前枚举组内成员，非独占则抛 `GROUP_NOT_EXCLUSIVE` 拒绝。

`versionId` 必须**继承**、不能改写为 `processDefId`——否则新建版本会变成另一个流程。
FORM 最小入参可选 `grids` 生成多个主表子表：需 `templateFormId` 指向带子表的表单，子表 BO 可给完整 `boName` 由平台随表单创建；`grids[].fields[].nestedGrid` 可生成一层嵌套子表。子表还支持 `pageLimit`/`summaryControl`/`gridSetting` 覆盖和列宽/对齐。UPDATE 时按 `boDefId`/`boDefName` 复用同一 grid formItemId，业务列按 `fieldName` 增量 upsert（保留列 id），未列出的列移除；`hiddenHead` 在 7.1 GA 不持久化，`pageModel` 由平台按 `pageLimit` 重算。

平台侧没有公开、稳定的 SDK 整体保存入口：`RepositoryAPI` 与 `BOCache`/`FormCache` 只读，
`BOModel`/`FormModel` 无 XML 出口。`apply` 走的是设计器 cmd，不属于 SDK 公开契约，
因此必须限定应用白名单并在每次保存后回读校验；实测结论见
[平台建模cmd清单 §6.5 / §6.6](../01-建模/平台建模cmd清单.md)。

三类快照的格式：

| 类型 | format | 来源 |
|---|---|---|
| PROCESS | **`define-json`** | 设计器 `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON` 返回的 `define`（画布 JSON） |
| BO | `platform-bo-model-json` | `BOModel` 逐属性派生 |
| FORM | `platform-form-model-json` | `FormModel` 逐属性派生 |

> **PROCESS 用 `define` 而不是 BPMN**（2026-11-11 变更）。
> 原因：`CONSOLE_M_PROCESS_DESIGNER_SAVE` 只接受 `define`，用 BPMN XML 做基线会让
> checksum 永远对不上。`bpmn-2.0` 已弃用（保留标记仅用于识别旧数据）。

> **流程的 checksum 排除易变字段**：平台每次读取都会重新生成 define 的顶层 `uuid`，
> 它与模型内容无关。若计入摘要，基线校验会永远不一致（实测：连续两次 discover
> 只有 `uuid` 不同，`elements`/`page`/`processProperties` 全部稳定）。

派生 JSON 只包含平台公开的 getter，不包含内部字段；跨版本比对时不能假设它与设计器里的
完整存储等价。Form 快照会附带 `relatedModels`，列出控件引用的 BO 及其是否可用。

计划落库在 `BO_EU_MCP_MODEL_PLAN`，`CHANGESJSON` 保存完整差异、`requested` 原始入参与
`desired` 展开结果，`IMPACTJSON` 保存摘要（变更条数与前 20 条路径）。计划状态可到
`PLANNED`、`VALIDATED`、`APPLIED`、`PARTIAL`、`STALE_BASELINE`、`FAILED`；
表单/BO 没有发布状态；流程发布后计划状态仍是 `APPLIED`（发布结果看响应的
`published` 字段），不会出现 `PUBLISHED`。

写入计划前必须先创建维护视图的流程实例，否则大文本字段无法保存。本实例的维护流程是
`obj_a7c812f0bfbd4342b27b4a65da07f9eb`：

```java
ProcessInstance instance = SDK.getProcessAPI()
        .createBOProcessInstance(MAINTENANCE_PROCESS_DEF_ID, user.getUID(), title);
SDK.getBOAPI().create(ModelBoFields.PLAN_BO, row, instance, user);
```

`createBOProcessInstance` 的第二个参数是 **uid**，不是 bindId；BO 行的 `BINDID`
由 `create(boName, bo, instance, user)` 自动写成流程实例 ID。

因为差异已经落库，`model.validate` 在调用方未传 `desiredContent` 时会回退读取
`CHANGESJSON`；只有库里也没有时才给出 `DESIRED_CONTENT_NOT_PROVIDED` 警告。

配置样例见 [examples/modeling-tools.json](examples/modeling-tools.json)。

### 响应字符串的 HTML 转义

平台的 `ResponseObject` 在序列化响应时会把字符串里的 `"` 转成 `&quot;`（同类还有
`&amp;`、`&lt;`、`&gt;`、`&#39;`）。客户端把 `model.discover` 返回的 `content`
原样回传给 `model.plan` 时，拿到的仍是转义态；如果服务端直接比对，每个含 JSON 的
字段（`componentSetting`、`defaultValueConfig`）都会被判成变更——实测一次报出 33 条
伪差异。

`ModelPlanService` 在接收边界对 `desiredContent` 递归反转义
（`normalizeDesired` / `unescapeHtml`），`model.plan` 与 `model.validate` 都走这条路径。
修复后同样的输入只剩真实的那一条变更。

### 配置录入与清理入口

`com.awspaas.user.apps.tools.mcpserver_seed_modeling_tools` 是运维用的 cmd，靠 `confirm`
区分动作：

| confirm | 作用 |
|---|---|
| `SEED_ATTACHMENT_TOOLS` | 6.3GA 管理员定向同步 `model.plan` 和 `form.attachment.sample`，保留其他工具定义 |
| `SEED_MODELING_TOOLS` | 复用（没有则新建）`STATUS=PUBLISHED` 的发布版，把当前版本预置的工具查重后录入 `BO_EU_MCP_TOOL_DEFINITION`（已存在且定义有变化时更新，**并自动重算发布版校验和**） |
| `RESEAL_RELEASE` | 按当前工具内容重算发布版 `RELEASE_CHECKSUM` 并回写。用于修复 `CHECKSUM_MISMATCH` |
| `CLEAN_TEST_PLANS` | 清理计划表与对应的维护实例；**必须**同时传 `before=yyyy-MM-dd`，只删除该日期及之前创建的记录，可再传 `createdBy` 限定创建人 |
| `RESET_BIGTEXT_SWITCH` | 把 `_platform.infra/bigTextInDB` 置回 `false`，恢复 `WorkFlowBigText` 存储路径 |

```bash
curl -s -X POST http://localhost:8088/r/jd \
  -H "Content-Type: application/x-www-form-urlencoded; charset=UTF-8" \
  --data-urlencode "cmd=com.awspaas.user.apps.tools.mcpserver_seed_modeling_tools" \
  --data-urlencode "confirm=SEED_MODELING_TOOLS" \
  --data-urlencode "sid=<SID>"
```

清理要先给时间窗，避免误删正式数据：

```bash
  --data-urlencode "confirm=CLEAN_TEST_PLANS" \
  --data-urlencode "before=2026-11-05" \
  --data-urlencode "createdBy=admin"
```

不传 `before` 会直接返回 `CLEANUP_WINDOW_REQUIRED`。返回体带 `removedRows`、
`removedInstances`、`skipped`、`cutoff`、`createdByFilter`、`failed`。

### 7 平台升级后同步工具定义

本机没有预设管理员会话时，可用[本机交互式维护](7平台应用生命周期.md#本机交互式维护)登录并选择新增工具。仅验收事务查询时选择 `1`。

适用于 `通用脚手架/aws7` 的 MCP 应用。应用类加载器更新后，第一次经认证的能力清单查询会触发只读检查，日志关键词为 `MCP_TOOL_DIFF`。触发点在获取发布快照之后，不会在每次请求重复比对。检查失败时记录 `unavailable`，没有发布版或校验和异常时先处理发布版。首次自动检查仅记数量，管理员随时可重新预览。

| 预览字段 | 判读和处理 |
|---|---|
| `added` | 代码中存在、平台未配置。逐项核对用途和权限后选择 |
| `changed` | 按 `actionCode` 列出变化字段，比较工具名、说明、解析后的输入输出 Schema、注解和排序号。JSON 对象键顺序不影响结果 |
| `onlyPublished` | 仅平台存在，可能是自定义或已从代码移除的工具。只列出，绝不自动删除。缺少 Handler 时发布校验仍会拒绝 |
| `disabled` | 已停用的定义。保持停用，不作为新增项 |

使用管理员专用 [同步脚本](examples/sync_7_tools.py)，按[原生管理员登录](7平台应用生命周期.md#原生管理员登录)或[本机与远程短时管理员会话](7平台应用生命周期.md#本机与远程短时管理员会话)选择目标，先做[管理员维护预检](7平台应用生命周期.md#独立管理员维护预检)。另一个 [只读比对脚本](../scripts/runtime-observe-agent/tests/check_tool_catalog.py) 可用现有普通测试身份读取公开清单，与本地构建产物对比，不能检查隐藏配置或生成可用于写入的预览编号。

```bash
mcp/.venv/bin/python scripts/runtime-observe-agent/tests/check_tool_catalog.py
mcp/.venv/bin/python mcp/examples/sync_7_tools.py
```

仅在管理员审阅并选定事务工具后执行以下命令。`PREVIEW_ID` 取自上一步的 `previewId`。脚本会先重新预览，结果过期或选择无效时停止。没有全选默认值。

```bash
mcp/.venv/bin/python mcp/examples/sync_7_tools.py --preview-id "$PREVIEW_ID" --apply diagnostic.transaction.snapshot
mcp/.venv/bin/python mcp/examples/verify_7_transaction_snapshot.py
```

两个管理动作都走 `com.awspaas.user.apps.tools.mcpserver_manage_definition`，沿用系统管理员校验，不加入 MCP 工具清单。

- `action=sync_preview` 绕开快照缓存读取唯一已发布版本，返回版本、有效数量、差异和 `previewId`。预览编号只用于检测变更，不授予权限。
- `action=sync_apply` 需附 `previewId`、英文逗号分隔的 `actionCodes` 和 `confirm=SYNC_SELECTED_TOOLS`。仅更新当前发布版中选定的新增和变化项。已有行保留权限码、版本、超时、分页限制和启停状态。新行使用既有种子默认值。执行前校验目标 Handler、重名和容量，遇到既有事务拒绝执行。复用 BO 写入和校验和重算，提交前验证结果，清理缓存，客户端再独立读取差异。
- `SYNC_STALE` 需重新预览。`APPLY_UNCONFIRMED`、`REVIEW_RELEASE` 或超时应先核对发布版、工具清单及校验和，避免自动重试。写入使用本地事务，同进程同步入口串行，不能保证其他节点或其他管理入口并发修改时的互斥。实际环境中请避免并行维护。回退 JAR 前先核对目标版本能否处理已发布工具。

2026-12-22 本机 7.1GA 已验证自动检查。发布前在线有效 39 项、代码 42 项，新增 `diagnostic.transaction.snapshot`、`app.plugin_listener.get`、`app.plugin_listener.set`，其余三类差异为零。管理员选择发布后，在线和代码均为 42 项，原 39 项可见定义不变。见[部署记录](7平台纯远程操作与排错.md#升级后工具数未变化)。

### 工具定义与发布管理

`com.awspaas.user.apps.tools.mcpserver_manage_definition` 管理工具定义与发布版本，
只挂在 cmd 上，**不注册成 MCP 工具**——外部模型不能给自己改定义。用 `action` 区分：

| action | 关键参数 | 作用 |
|---|---|---|
| `sync_preview` / `sync_apply` | 仅 7 版本，见[升级后同步](#7-平台升级后同步工具定义) | 预览差异并确认选定项 |
| `define` | `releaseVersion`、`actionCode`、`toolName`、`description`、`inputSchema`，其余可选 | 往 DRAFT 版本加一条工具；版本不存在时自动建 DRAFT |
| `update` | `releaseVersion`、`actionCode` + 要改的字段 | 修改 DRAFT 版本里的单条工具 |
| `enable` / `disable` | `releaseVersion`、`actionCode` | 启停单条工具 |
| `publish` | `releaseVersion` | 校验 → 算校验和 → 置 `PUBLISHED`，其它发布版置 `DISABLED` |
| `releases` | 无 | 版本清单（含校验和、状态、实例 ID） |
| `release` | `releaseVersion` | 单版详情 + 工具列表 |
| `delete` | `releaseVersion` | 删除未发布版本（DRAFT/DISABLED）及其维护实例 |

参数为空的字段一律视为「未提供」，因此 `update` 只改实际传了的字段。已发布版本拒绝
`define`/`update`/`enable`/`disable`，返回 `RELEASE_NOT_DRAFT`。

**校验和**：发布时把「版本号 + 按 `sortNo`、`actionCode` 排序后的工具定义」序列化为
键名全排序的稳定 JSON，取 SHA-256 写入 `BO_EU_MCP_TOOL_RELEASE.CHECKSUM`。运行时每次
加载发布版都会重算比对，不一致直接返回 `CHECKSUM_MISMATCH`——这是发现「绕过发布流程
直接改库」的唯一手段。历史数据校验和为空时跳过比对。

```bash
curl -s -X POST http://localhost:8088/r/jd \
  -H "Content-Type: application/x-www-form-urlencoded; charset=UTF-8" \
  --data-urlencode "cmd=com.awspaas.user.apps.tools.mcpserver_manage_definition" \
  --data-urlencode "action=publish" \
  --data-urlencode "releaseVersion=MCP_TEST_V1" \
  --data-urlencode "sid=<SID>"
```

对已发布版本再调一次 `publish` 表示「重新签署」：只重算校验和，不触发版本切换。

## 运行时保障

### 幂等键

`_execute` 的 `idempotencyKey` 现在会落库到 `BO_EU_MCP_IDEMPOTENCY`，查询键是
`KEYHASH = SHA-256(uid|actionCode|idempotencyKey)`；行的 `BINDID` 另用独立 UUID，
因为平台 BINDID 列宽有限，塞 64 位哈希会报「长度超长」。

| 场景 | 行为 |
|---|---|
| 首次请求 | 写 `RUNNING` → 执行 → 写 `DONE` |
| 同键、已 `DONE`、响应 ≤ 3800 字符 | 直接返回缓存的响应，**不重新执行工具** |
| 同键、已 `DONE`、响应过大未缓存 | 抛 `DUPLICATE_REQUEST`，返回原 `requestId` 与响应摘要 |
| 同键、仍 `RUNNING` 且在 5 分钟租约内 | 抛 `REQUEST_IN_PROGRESS` |
| 同键、上次 `FAILED` 或租约已过期 | 允许重新占用并执行 |

表不存在时整体降级为「不去重」，只记一条告警并在 60 秒内不再探测，因此可以先上代码后建表。
字段清单见 `MCP配置BO与字段清单.md`；过期记录用
`confirm=CLEAN_IDEMPOTENCY&before=yyyy-MM-dd` 清理。

### 工具超时

`TIMEOUT_SECONDS` 现在真正生效：工具在独立守护线程池里执行，`Future.get(timeout)`
到期后 `cancel(true)` 并抛 `TOOL_TIMEOUT`。默认 20 秒，在 BO 里按工具调。

### 能力快照缓存

`McpCapabilityRepository.loadPublishedSnapshot()` 带 30 秒本地缓存，`execute` 不再每次都做
「1 次发布记录查询 + 1 次最多 501 行子表查询」。`manage_definition` 的
`define/update/enable/disable/publish/delete` 会主动 `invalidate()`；集群各节点最长 30 秒后自然一致。

### SID 自动续期

`--sid-url` 系列参数（或对应 `AWS_MCP_SID_*` 环境变量）已接线。会话失效时
`_request_cmd` 会刷新 SID 并重试一次。默认的失效码集合包含
`UNAUTHENTICATED`、`401`、`403`——AWS 的 cmd 通道在会话失效时返回 HTTP 200 +
`result:"error"`，所以只看 HTTP 状态码是识别不出来的。

## BPM cmd 接口契约

7.x 的普通 cmd 使用 `POST /r/jd`，`Content-Type` 为
`application/x-www-form-urlencoded; charset=UTF-8`，参数放在表单体中，因此不受 URL 长度限制。
这也是建模工具能一次提交完整模型内容的前提。

| 参数 | capabilities cmd | execute cmd |
|---|---|---|
| `cmd` | 能力清单命令 | 执行命令 |
| `sid` | 可选 BPM Session | 可选 BPM Session |
| `requestId` | 请求关联 ID | 请求关联 ID |
| `actionCode` | 无 | 能力的固定动作编码 |
| `version` | 无 | 能力版本 |
| `idempotencyKey` | 无 | 与 `requestId` 相同的幂等键 |
| `payload` | 无 | JSON 字符串，后台解析为业务参数 |

能力清单 cmd 返回的 `data` 核心结构见 [examples/capabilities.json](./examples/capabilities.json)：

```json
{
  "result": "ok",
  "data": {
    "version": "2026-09-14T10:00:00Z",
    "capabilities": [
      {
        "actionCode": "task.list.mine",
        "toolName": "list_my_tasks",
        "description": "查询当前用户有权查看的待办任务。",
        "version": "1",
        "enabled": true,
        "inputSchema": {
          "type": "object",
          "properties": {
            "page": {"type": "integer", "minimum": 1}
          },
          "additionalProperties": false
        },
        "outputSchema": {
          "type": "object",
          "properties": {
            "total": {"type": "integer"},
            "items": {"type": "array"}
          },
          "required": ["total", "items"]
        },
        "annotations": {
          "readOnlyHint": true,
          "destructiveHint": false,
          "idempotentHint": true,
          "openWorldHint": false
        }
      }
    ]
  }
}
```

BPM 侧至少需要提供两个固定白名单命令（本项目为
`com.awspaas.user.apps.tools.mcpserver_capabilities` 和
`com.awspaas.user.apps.tools.mcpserver_execute`）。Controller 负责读取 `UserContext`、`RequestParams`，校验
`actionCode` 与参数，再调用 BO/流程/组织等 SDK；不要把客户端传入的类名、方法名、SQL
或脚本直接反射执行。`execute` 的 `payload` 是 JSON 字符串，后台应先解析并按该动作的
JSON Schema 做服务端校验。

执行 cmd 收到的业务参数等价于以下 JSON：

```json
{
  "actionCode": "task.list.mine",
  "version": "1",
  "requestId": "UUID",
  "idempotencyKey": "UUID",
  "payload": {"page": 1}
}
```

成功响应可以使用任一形式：

```json
{"result": "ok", "data": {"total": 0, "items": []}}
```

```json
{"success": true, "data": {"total": 0, "items": []}}
```

AWS 后台必须根据调用方身份重新做权限校验。`actionCode` 只能映射到代码中注册的白名单 Handler，不允许从配置执行任意类名、SDK 方法、SQL 或脚本。

## 鉴权

若 BPM 入口启用了 Session 校验，`AWS_MCP_SID` 通过环境变量传入：

```bash
AWS_MCP_SID=<provided-at-runtime> ./start.sh
```

默认 MCP Server 只监听本机。对外提供服务时必须配置入站 Token 和 Host 白名单：

```bash
MCP_SERVER_TOKEN=secret \
./start.sh --host 0.0.0.0 --allowed-host 'mcp.example.com:*'
```

客户端使用：

```text
Authorization: Bearer secret
```

生产环境还应通过反向代理提供 TLS、限流和访问日志。`/health` 不要求 Token，只返回连接状态，不返回凭据或能力详情。

### 7平台管理员只读诊断工具

| actionCode | Tool | 默认与限制 |
|---|---|---|
| `diagnostic.log.files` | `diagnostic_log_files` | 原生日志文件列表，最多200项 |
| `diagnostic.log.tail` | `diagnostic_log_tail` | 当前实例文件/50行/asc；最多200行，关键词只搜尾部窗口，常见凭据脱敏 |
| `diagnostic.thread.snapshot` | `diagnostic_thread_snapshot` | slow/top/all；默认20项/16帧，最大50项/32帧；all可定位线程和锁拥有者 |
| `diagnostic.process.snapshot` | `diagnostic_process_snapshot` | 仅传 `processInstanceId`，见[7 单实例只读诊断](../06-运维排错/流程卡住的排查.md#7-平台单实例只读诊断)和[只读复验](./examples/verify_7_process_diagnostic.py) |

另有 [活动事务查询](7平台日志与线程定位.md#活动事务查询) `diagnostic.transaction.snapshot`，已在本机发布并通过空参数快照回读。上述诊断均管理员限定、不接受任意文件路径或强停动作。7原生SLA的opTime是秒，all没有业务任务执行时长。参数和未测范围见[7日志线程专题](./7平台日志与线程定位.md)。

### 无会话 SID 引导

7.1GA 本地分进程使用 `--profile business` 与 `--profile app-admin`，见[通道配置与实测范围](7平台应用生命周期.md#管理员通道与普通办理通道分离)。`adminUid` 只约束配置维护者。独立管理进程可选用[管理员自动认证](7平台应用生命周期.md#管理员自动认证)。

> 7浏览器OAuth回跳的sid可能是Cookie名称，脱离Cookie不能当作后台真实SID。后台仍使用本节受控引导；差异及入口验证见[7平台单点](./7平台第三方单点.md)。

若没有可用的长期 SID，MCP Server 可以调用平台的
`com.awspaas.user.apps.tools.mcpserver_bootstrapSid`（`session=false`），换取一个绑定固定
服务账号的短时 SID。管理员 `admin` 的会话使用 `sessionScope=A`，普通账号使用平台默认作用域。请求携带 `payload`、`mcpTimestamp`、`mcpNonce`、
`mcpSignature`；签名原文为
`cmd + "\n" + timestamp + "\n" + nonce + "\n" + lowercaseHex(sha256(UTF8(payload)))`，
值为 `Base64Url(HMAC-SHA256(secret, 原文))`。`payload` 必须是无空白的紧凑 JSON：
平台会把它去空白后再交给 Controller，含空格的签名一定失败。

平台会把 `clientIp` 参数替换成真实来源 IP，来源白名单因此可信；`secret` 放在平台的
`conf/mcp-sid-bootstrap.properties`（0600）和 MCP Server 的环境变量里，不进源码、日志和
仓库。拿到 `sid` 后照常用于 `/r/jd`，用完以 `action=destroy` 立即销毁。

6.3GA 的 `SSOUtil.registerClientSessionNoPassword` 四参调用按 `uid, deviceLang, ip, deviceType` 传值。PC 设计器使用 `cn` 和 `pc`。本机安装目录默认从 `${AWS63_HOME}/bin/conf/mcp-sid-bootstrap.properties` 读取配置，MCP Server 设置 `AWS_MCP_SID_TYPE=bootstrap` 和同一份 `AWS_MCP_SID_BOOTSTRAP_SECRET`。6.3GA 的取会话、失效续期和关闭销毁已用正式构建包实测。

7.1 GA 的实现、配置键和错误码见
[mcpserver README](../通用脚手架/aws7/com.awspaas.user.apps.tools.mcpserver/README.md)
的「SID 引导入口」。该入口属于 `06-运维排错/反模式红线.md` §4 的受控例外，默认关闭。

## stdio 模式

本机 MCP 客户端也可以直接拉起：

```bash
uv run --project /absolute/path/to/mcp aws-dynamic-mcp \
  --transport stdio \
  --aws-url https://aws.example.com \
  --sid "$BPM_SID"
```

stdio 模式不能交互询问地址，因此必须传 `--aws-url` 或设置 `AWS_MCP_GATEWAY_URL`。

旧版 HTTP 网关兼容

如果暂时不能部署 BPM cmd，可设置 `AWS_MCP_REQUEST_MODE=gateway`，恢复旧的：

```text
GET  {地址前缀}/capabilities
POST {地址前缀}/execute
```

新部署默认使用 `cmd`，不要同时把 BPM 实例地址和 `/r/jd` 路径重复配置。

## 配置项

| 环境变量 | 默认值 | 说明 |
|---|---:|---|
| `AWS_MCP_GATEWAY_URL` | 无 | BPM 实例地址前缀；旧 gateway 模式下为网关地址 |
| `AWS_MCP_REQUEST_MODE` | `cmd` | `cmd` 或兼容旧协议的 `gateway` |
| `AWS_MCP_CMD_PATH` | `/r/jd` | 当前部署的 BPM cmd JSON 入口 |
| `AWS_MCP_CMD_METHOD` | `POST` | cmd 请求方法，7.x 用 `POST` 表单；`GET` 仅用于排错 |
| `AWS_MCP_CAPABILITIES_CMD` | `com.awspaas.user.apps.tools.mcpserver_capabilities` | 能力清单 Controller 命令 |
| `AWS_MCP_EXECUTE_CMD` | `com.awspaas.user.apps.tools.mcpserver_execute` | 工具执行 Controller 命令 |
| `AWS_MCP_SID` | 无 | BPM Session；不要写入日志或代码库 |
| `AWS_MCP_SID_URL` | 无 | 会话服务地址；配上后支持自动获取与续期 SID |
| `AWS_MCP_SID_TYPE` | `frontend` | `frontend`、`backend` 或 `bootstrap`（无会话引导） |
| `AWS_MCP_SID_USER_ID` | 无 | `frontend` 类型必填，取会话时用的 BPM 用户 |
| `AWS_MCP_SID_BASIC_USER` | 无 | 会话服务的 Basic 认证用户名 |
| `AWS_MCP_SID_BASIC_PASSWORD` | 无 | 会话服务的 Basic 认证口令 |
| `AWS_MCP_SID_BOOTSTRAP_SECRET` | 无 | 无会话引导的 HMAC 密钥；`bootstrap` 类型必填，不进日志和仓库 |
| `AWS_MCP_SID_BOOTSTRAP_CMD` | `com.awspaas.user.apps.tools.mcpserver_bootstrapSid` | 无会话引导 Controller 命令 |
| `AWS_MCP_SID_SESSION_ERROR_CODES` | 内置集合 | 逗号分隔；命中即刷新 SID 并重试一次 |
| `AWS_MCP_TOKEN` | 无 | 可选的前置网关 Bearer Token |
| `AWS_MCP_TIMEOUT` | `20` | AWS 请求超时秒数 |
| `AWS_MCP_VERIFY_TLS` | `true` | 是否验证 AWS TLS 证书 |
| `MCP_SERVER_TOKEN` | 无 | 外部客户端访问 MCP Server 的 Token |
| `MCP_HOST` | `127.0.0.1` | MCP 监听地址 |
| `MCP_PORT` | `8000` | MCP 监听端口 |
| `MCP_REFRESH_SECONDS` | `30` | 能力刷新间隔，最小 1 秒 |

## 本地验证

```bash
uv run --project mcp python -m unittest discover -s mcp/tests -v
```


## 6.3GA 数据库视图新增能力（2026-12-10）

6.3GA的modelType=BO已支持entityType=VIEW新建及仅viewSql更新，本地COMMON、SQL自动推导字段、原生保存和回读验证，复用现有建模工具。7的对应实现亦已在本机验证，见[7平台BO视图SQL建模](./7平台BO视图SQL建模.md)。详见 [BO视图SQL建模](6.3GA BO视图SQL建模.md)。

## 7平台 BO VIEW SQL建模（2026-12-10）

7已支持本地COMMON数据库视图CREATE、仅viewSql更新、SQL字段推导及原生保存/回读。该专题验收时仍为29项工具，只定向更新model.plan说明，其余28项定义不变。实测包含UNION、JOIN派生表、旧基线/来源变化拒绝、并发同名保护和只读结果核对；详见[7平台BO视图SQL建模](./7平台BO视图SQL建模.md)。DW页面台账沿用独立契约。

## 7平台表单脚本覆盖范围（2026-12-10核对）

实施前缺口见[能力核对](./7平台表单脚本能力核对.md)。随后已补原生字段/子表事件目标、scriptPatch安全增量、行布局/跨列及节点表单/子表操作权限，并完成两条普通账号设计态业务链、4条正式意见及页面回看。该专题验收时仍29项工具，仅model.plan定义变化；当前契约与边界见[7平台表单事件与权限建模](./7平台表单事件与权限建模.md)。

## 6.3GA参考录入后计算规则排查（2026-12-11）

已复现TEXT/返回文本AT公式新增成功、参考录入为空，简单数值乘法在本机通过。两条计算引擎及刷新时序不同，已验证SQL映射和限定测试表单的加载完成后逐行计算办法；没有新增工具或改产品源码。见[原因、代码与验收](../06-运维排错/6.3GA参考录入后子表计算规则不生效.md)。

## 7 平台变更集恢复

[7 采购报表断点恢复](../05-实施交付/已运行流程的变更.md#7-平台采购报表断点恢复)已验证两轮。先用[只读核对脚本](./examples/verify_7_change_set.py)，需要演练时再用[独立报表入口](./examples/change_set_7_tax.py)。[7 旧画布和保存历史](../05-实施交付/已运行流程的变更.md#7-旧画布加载和保存历史分开排查)分别说明历史格式和旧源图加载失败。

## 跨模型变更集与断点续跑（6.3GA）

本地协调器 `src/aws_dynamic_mcp/change_set.py` 将基线、依赖、步骤进度、验证结果和显式补偿保存在权限为 0700/0600 的本机目录。它复用现有 MCP 建模工具，不新增平台工具或变更 Java JAR。样例 `examples/63-change-set-live.py` 只演练含税台账排序，并把主 BO 设为受保护的跨模型前提。先设置已经授权的 `AWS_MCP_SID`，再运行 `--initialize` 固定快照清单；之后使用 `--apply` 执行或续跑、`--status` 查看、`--rollback STEP_ID` 补偿单步。不要重建覆盖旧清单来“续跑”。

```bash
.venv/bin/python examples/63-change-set-live.py --initialize
.venv/bin/python examples/63-change-set-live.py --apply --stop-after sort-ascending
.venv/bin/python examples/63-change-set-live.py --apply
.venv/bin/python examples/63-change-set-live.py --rollback sort-descending
.venv/bin/python examples/63-change-set-live.py --rollback sort-ascending
```

`--stop-after` 是进程中断注入点。若演练停在断点，先用同一清单、新进程续跑或按已验证步骤回退。该执行器不是事务，清单只允许 BO、DW、PROCESS 快照，且每步必须人工给出读回条件与 `rollbackPatch`。当前实测限定一项 DW 写入、关联 BO 基线保护；没有把 FORM 模板、字典、发布、删除、流程版本切换或多系统副作用纳入通用回退。详见[真实中断续跑与补偿记录](../05-实施交付/已运行流程的变更.md#含税改造的跨模型变更集与断点恢复)。
