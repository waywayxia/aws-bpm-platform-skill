# 示例：费用报销（BO + 表单 + 流程 + 实例）

一份**可端到端跑通**的完整样例，覆盖数据层、表单（含子表）、带分支流程，
以及从建模到发起实例的全部调用参数。

> 全部参数于 2026-11-13 在 7.1 GA 实测跑通并通过校验。
> 平台实际生成的 ID 因环境而异，示例中标注为 `<占位>` 的需替换。

> 🔴 **这份示例覆盖到「发起实例」，全程可在设计态完成；发布是可选的独立一步。**
>
> | 用到哪一步 | 谁 | 说明 |
> |---|---|---|
> | 第 1–4 步（BO / 表单 / 流程建模） | **agent** | `mode=DRAFT`，+ `model.discover` 回读校验 |
> | 第 5 步（授权 + 发起实例 / 办理） | **agent** | **设计态即可**，不需要发布 |
> | 发布为运行版（示例中 `"mode": "PUBLISH"`） | **用户决定** | 面向最终用户的不可逆状态变更 |
>
> 关键：**跑实例 ≠ 发布**。设计态（`versionStatus=0`）流程就能完整跑通，
> 挡启动的只有**授权**。所以示例第 5 步的 `"mode": "PUBLISH"` 应改为不传
> （默认 `DRAFT`），流程照常能跑完。
> 职责边界见 [../6.3GA差异与适配.md §5.19](../../../63ga/mcp/6.3GA差异与适配.md)。

## 目录

1. [整体结构](#1-整体结构)
2. [第 1 步：主表 BO](#2-第-1-步主表-bo)
3. [第 2 步：明细表 BO](#3-第-2-步明细表-bo)
4. [第 3 步：表单（含子表）](#4-第-3-步表单含子表)
5. [第 4 步：流程（带分支）](#5-第-4-步流程带分支)
6. [第 5 步：授予启动权限](#6-第-5-步授予启动权限)
7. [第 6 步：发起实例](#7-第-6-步发起实例)
8. [业务背景与设计意图](#8-业务背景与设计意图)
9. [验证清单](#9-验证清单)
10. [常见失败](#10-常见失败)

## 1. 整体结构

```text
BO_EU_EXPENSE_MAIN      主表：申请人 / 报销金额 / 费用类型 / 报销事由
BO_EU_EXPENSE_DETAIL    子表：费用项目 / 金额 / 发生日期 / 发票号 / 备注
       ↓
费用报销单（表单）        主表 4 字段 + 子表 5 列
       ↓
费用报销审批（流程）      起草 → 部门审批 →〔按金额分流〕→ 财务归档
```

流程走向：

```text
        (开始)
           ↓
         起草              ← 申请人
           ↓
        部门审批
           ↓
      ◇ 按金额分流 ◇
    ↙                ↘
「5000以内」      「超过5000」
    ↓                  ↓
  主管审批          总监审批        ← 超过 5000 走兜底分支
      ↘              ↙
      ◇ 汇聚 ◇
           ↓
        财务归档
           ↓
        (结束)
```

`layout: "vertical"` 竖向布局，**不生成泳池泳道**。

## 2. 第 1 步：主表 BO

```jsonc
// actionCode: model.plan
{
  "modelType": "BO",
  "modelId": "EXPENSE_MAIN",        // 只写裸名，平台自动加 BO_EU_ 前缀
  "operation": "CREATE",
  "desiredContent": {
    "appId": "com.example.app",
    "name": "EXPENSE_MAIN",         // ← 不要写成 BO_EU_EXPENSE_MAIN，否则会变成 BO_EU_BO_EU_...
    "title": "费用报销单",
    "categoryName": "测试业务v2",
    "fields": [
      {"name": "APPLICANT",    "title": "申请人",   "columnType": "string", "length": 64},
      {"name": "AMOUNT",       "title": "报销金额", "columnType": "number", "length": 12},
      {"name": "EXPENSE_TYPE", "title": "费用类型", "columnType": "string", "length": 64},
      {"name": "REASON",       "title": "报销事由", "columnType": "string", "length": 1000}
    ]
  }
}
```

> `categoryName` 不存在时平台会自动创建，无需单独的建分类调用。

## 3. 第 2 步：明细表 BO

```jsonc
// actionCode: model.plan
{
  "modelType": "BO",
  "modelId": "EXPENSE_DETAIL",
  "operation": "CREATE",
  "desiredContent": {
    "appId": "com.example.app",
    "name": "EXPENSE_DETAIL",
    "title": "费用明细",
    "categoryName": "测试业务v2",
    "fields": [
      {"name": "ITEM",        "title": "费用项目", "columnType": "string", "length": 64},
      {"name": "AMOUNT",      "title": "金额",     "columnType": "number", "length": 12},
      {"name": "OCCUR_DATE",  "title": "发生日期", "columnType": "date"},
      {"name": "INVOICE_NO",  "title": "发票号",   "columnType": "string", "length": 64},
      {"name": "REMARK",      "title": "备注",     "columnType": "string", "length": 200}
    ]
  }
}
```

然后对两个 BO 分别 `model.validate` + `model.apply`。

**预期结果**：`columnType` 与 `componentId` 的映射。

| 声明 | `columnType` | `componentId` |
|---|---|---|
| `string` | `TEXT` | `AWSUI.Text` |
| `number` | `NUMBER` | `AWSUI.Number` |
| `date` | `DATE` | `AWSUI.DateTime` |

## 4. 第 3 步：表单（含子表）

本节的 `grids[]` 参数用于 7.1 GA。6.3GA 使用 `form.source` 绑定子表，并把模板中的子表行放在审批区之前。见 [6.3GA 表单布局规范](../../../63ga/mcp/6.3GA差异与适配.md#63ga-表单布局规范)。

子表需要克隆一个既有的 `grid` 结构（`gridSetting` 有 32 个键，缺键会让平台 NPE）。
这里用 `templateFormId` 指向一张已有子表的表单；若环境里没有，则由内置
`grid-template.json` 自举。

```jsonc
// actionCode: model.plan
{
  "modelType": "FORM",
  "modelId": "<新表单ID，UUID>",
  "operation": "CREATE",
  "desiredContent": {
    "appId": "com.example.app",
    "title": "费用报销单",
    "boName": "BO_EU_EXPENSE_MAIN",   // ← 这里要写**完整表名**
    "categoryName": "测试业务v2",
    "fields": [
      {"name": "APPLICANT",    "label": "申请人"},
      {"name": "AMOUNT",       "label": "报销金额"},
      {"name": "EXPENSE_TYPE", "label": "费用类型"},
      {"name": "REASON",       "label": "报销事由"}
    ],
    "grids": [
      {
        "title": "费用明细",
        "boModelId": "<BO_EU_EXPENSE_DETAIL 的 modelId>",
        "templateFormId": "<一张已有子表的表单ID，可选>",
        "fields": [
          {"name": "ITEM",       "title": "费用项目"},
          {"name": "AMOUNT",     "title": "金额"},
          {"name": "OCCUR_DATE", "title": "发生日期"},
          {"name": "INVOICE_NO", "title": "发票号"},
          {"name": "REMARK",     "title": "备注"}
        ]
      }
    ]
  }
}
```

> 注意 `boName` 与 `name` 的前缀规则不同：
> BO 的 `name` 写**裸名**（平台加前缀），表单的 `boName` 写**完整表名**。

**预期结果**：子表列的组件按 BO 类型自动推断。

| 字段 | BO 类型 | 推断出的组件 |
|---|---|---|
| `ITEM` | TEXT | `AWSUI.Text` |
| `AMOUNT` | NUMBER | `AWSUI.Number` |
| `OCCUR_DATE` | DATE | `AWSUI.DateTime` |
| `INVOICE_NO` | TEXT | `AWSUI.Text` |
| `REMARK` | TEXT | `AWSUI.Text` |

校验方式：读 `formConfig.grids[0]`，应有 32 键 `gridSetting` + 8 个系统列 + 5 个业务列。

## 5. 第 4 步：流程（带分支）

```jsonc
// actionCode: model.plan
{
  "modelType": "PROCESS",
  "modelId": "<新流程ID，形如 obj_ 开头>",
  "operation": "CREATE",
  // ⚠️ agent 建模验证：删掉这一行（默认 DRAFT，停在设计态）。
  //    保留 PUBLISH 仅适用于「用户已确认发布」，见文首职责边界。
  "mode": "PUBLISH",
  "desiredContent": {
    "appId": "com.example.app",
    "title": "费用报销审批",
    "categoryName": "测试业务v2",
    "layout": "vertical",                          // 竖向、无泳池泳道
    "formId": "<表单ID，绑定到所有节点>",
    "tasks": [
      {"title": "起草", "route": {"type": "creator"}},
      {
        "title": "部门审批",
        "route": {"type": "creator"},
        "branch": {
          "type": "exclusive",
          "label": "按金额分流",
          "paths": [
            {
              "label": "5000以内",
              "condition": {
                "scope": "BO_DATA",
                "boName": "BO_EU_EXPENSE_MAIN",
                "field": "AMOUNT",
                "op": "<=",
                "value": "5000"
              },
              "tasks": [{"title": "主管审批", "route": {"type": "creator"}}]
            },
            {
              "label": "超过5000",
              "default": true,                     // 兜底：条件全不满足时走这里
              "condition": {
                "scope": "BO_DATA",
                "boName": "BO_EU_EXPENSE_MAIN",
                "field": "AMOUNT",
                "op": ">",
                "value": "5000"
              },
              "tasks": [{"title": "总监审批", "route": {"type": "creator"}}]
            }
          ]
        }
      },
      {"title": "财务归档", "route": {"type": "creator"}}
    ]
  }
}
```

**预期结果**：

- `apply` 返回 `status: APPLIED`，`published: true`
- 警告里有「默认出线：超过5000（条件保留）」
- `versionStatus` 为 `1`

> `default` 与 `condition` 不冲突：`defaultLine` 只是网关上指向某条线的指针，
> 被指向的线照常携带条件。

## 6. 第 5 步：授予启动权限

🔴 **发布成功 ≠ 能启动。** 除 `admin` 外都必须显式授权。

```jsonc
// actionCode: process.start.grant
{
  "appId": "com.example.app",
  "processDefId": "<流程ID>"
  // securityGroupIds 省略 → 自动解析「管理员组」
}
```

**预期结果**：

```json
{
  "securityGroups": [{"id": "...", "groupName": "管理员组"}],
  "granted": true,
  "verified": true,
  "acList": [
    {"acTypeName": "流程可启动", "memberCount": 1},
    {"acTypeName": "授权权限组", "memberCount": 1}
  ]
}
```

## 7. 第 6 步：发起实例

```jsonc
// actionCode: instance.start
{
  "processDefId": "<流程ID>",
  "title": "王明的费用报销（8600元）",
  "businessKey": "EXP-2026-001"
}
```

**预期结果**：

```json
{
  "processInstanceId": "<实例ID>",
  "processDefId": "<流程ID>",
  "businessKey": "EXP-2026-001",
  "title": "王明的费用报销（8600元）",
  "state": "active",
  "tasks": [
    {
      "taskInstanceId": "<任务ID>",
      "activityDefinitionId": "<活动定义ID>",
      "title": "(起草)王明的费用报销（8600元）",
      "target": "admin",
      "state": 1,
      "beginTime": "2026-11-13T09:23:17Z"
    }
  ]
}
```

接着办理：

```jsonc
// actionCode: task.complete
{"taskInstanceId": "<任务ID>", "comment": "报销申请已核对"}
```

**流转结果**为 `state=active`，待办变为部门审批。**审批记录**还应按刚办理的任务实例 ID 查到办理人、时间、审核动作和留言。6.3GA 由 MCP 工具暂存意见并随办理提交，省略 `outcome` 时沿用已暂存动作或节点默认动作。当前 7.1 MCP 还需接入意见暂存，然后按相同判据复验。见[审批记录要求](../../02-流程引擎/实例生命周期.md#53-审批记录)。

> `instance.start` 内部会先预热流程定义缓存。
> 自行调 SDK 时须先 `getRepositoryAPI().getProcessDefinition(processDefId)`，
> 否则 `start` 报「参数[NoneStartEvent事件定义]是必须的」。

## 8. 业务背景与设计意图

这个样例刻意覆盖了几个高频建模场景，参数不是随手写的：

| 设计点 | 用意 |
|---|---|
| 主表 + 子表 | 报销单必有的「一张单多条明细」，验证子表自举与列组件推断 |
| 金额作为分支条件 | 最典型的按数值分流，验证 `BO_DATA` 条件 |
| 「超过5000」设 `default` | 演示兜底分支 —— 金额字段为空或不符时不至于卡死 |
| `layout: vertical` | 覆盖竖向布局（无泳道）这条路径 |
| `businessKey` | 演示外部系统反查，如 `EXP-2026-001` |

## 9. 验证清单

按顺序逐项确认，**每步都要回读，不能只看返回值**。

**A. agent 建模 + 设计态跑通（做到这里就完成）**

```text
□ BO 两表建好        → model.list 能看到 BO_EU_EXPENSE_MAIN / BO_EU_EXPENSE_DETAIL
□ BO 字段类型正确    → AMOUNT=NUMBER、OCCUR_DATE=DATE
□ 表单子表生成       → formConfig.grids 长度=1，gridSetting 含 renderType=grid
□ 子表列组件正确     → AMOUNT→AWSUI.Number、OCCUR_DATE→AWSUI.DateTime
□ 流程为设计态       → versionStatus=0
□ 分支默认出线       → 网关元素 defaultLine 非空
□ 回读一致           → model.discover 的 checksum 与 apply 报告一致
□ 权限已授予         → 能启动即算通（6.3 的 verified 恒 false，见 6.3GA §5.18）
□ 实例已启动         → state=active 且 tasks 非空
□ 办理可流转         → task.complete 后核对下一节点或办结状态
□ 审批记录完整       → 按任务实例 ID 核对办理人、时间、审核动作和留言
□ 6.3GA 表单顺序     → 运行页按主表字段、明细子表、审批记录自上而下排列
□ 流程仍是设计态     → 全程 versionStatus 保持 0（**不需要发布**）
```

> 以上全部可在**设计态**完成。挡启动的只有授权，不是发布状态。

**B. 发布（由用户决定）**

```text
□ 流程已发布         → versionStatus=1
```

> ⚠️ 发布后流程对已授权用户可见、可发起，平台无常规入口转回设计态。
> 这是面向最终用户的状态变更，属用户决策；agent 不自行发布。
> **跑实例 ≠ 发布**——A 组已经证明了「能跑」，B 组只是「要不要上线」。

## 10. 常见失败

| 报错 | 真实原因 | 处理 |
|---|---|---|
| 「流程定义[xxx]没有启动权限」 | 未授权（`PermAPI` 单查却可能返回 true） | 跑第 5 步 |
| 「参数[NoneStartEvent事件定义]是必须的」 | **定义缓存未预热**，或首节点 `routeTxt` 缺键 | 先读定义；或用 `instance.start` |
| 「账户不存在。uid:同意」 | `completeTask` 参数位错，按钮名传到了 uid | 用 `completeTask(TaskInstance, UserContext)` |
| 「连线表达式设置了业务参数，该字段被删除了」 | `condition.boName`/`field` 指向不存在的字段 | 核对 BO 实际字段 |
| 子表保存 500 / NPE | `gridSetting` 缺键 | 用 `templateFormId` 或内置模板 |

完整的报错分析与堆栈见
[02-流程引擎/实例生命周期.md](../../02-流程引擎/实例生命周期.md)。

## 参考

- [参数速查.md](../参数速查.md) —— 全部枚举与字段说明（本例只用到其中一部分）
- [错误码索引.md](../错误码索引.md) —— 报错后查这里
- [mcp/README.md](../README.md) —— 工具清单与参数说明
- [01-建模/平台建模cmd清单.md](../../01-建模/平台建模cmd清单.md) —— 底层 cmd 与实测陷阱 F1–F20
- [02-流程引擎/实例生命周期.md](../../02-流程引擎/实例生命周期.md) —— 运行态链路
