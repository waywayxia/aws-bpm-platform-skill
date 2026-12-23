# MCP 配置 BO 与字段清单

本文件是**手工建模依据**：在 AWS 设计器里建这两张 BO 及其维护表单时，字段名必须与本文完全一致。

代码侧唯一的字段映射入口是 `通用脚手架/aws7/com.awspaas.user.apps.tools.mcpserver/src/main/java/com/awspaas/user/apps/tools/mcpserver/config/McpBoFields.java`。如果设计器里不得不改名，**只改 `McpBoFields.java`，不要改本文之外的代码**。

> 适用范围：当前 `mcpserver` 代码（只读运行时工具 `task.list.mine`、`process.status.get`）。
> 建模工具（`discover_model` 等）所需的计划表见 §3，属于读法一的追加内容，**可以稍后建**。

---

## 1. 主表：`BO_EU_MCP_TOOL_RELEASE`

一条记录 = 一个「已发布的工具集版本」。运行时要求**有且仅有一条 `STATUS=PUBLISHED`**，
多于一条会直接报 `MULTIPLE_PUBLISHED_RELEASES`，零条报 `NO_PUBLISHED_RELEASE`。

| 物理字段名 | 建议控件类型 | 长度 | 必填 | 说明 |
|---|---|---|---|---|
| `RELEASE_VERSION` | 文本 | 64 | 是 | 发布版本号，会作为 MCP 能力清单的 `version` 返给客户端。空值会报 `INVALID_CONFIGURATION` |
| `STATUS` | 文本（建议用单选） | 20 | 是 | `DRAFT` / `PUBLISHED` / `DISABLED`。查询条件是 `STATUS = 'PUBLISHED'`，大小写必须一致 |
| `DESCRIPTION` | 多行文本 | 500 | 否 | 版本说明 |
| `CHECKSUM` | 文本 | 64 | 否 | 预留字段。**当前代码只读不用**，填空或不填均可（§2.2 已记录） |
| `PUBLISHED_BY` | 文本 | 64 | 否 | 发布人 UID |
| `PUBLISHED_AT` | 日期时间 | — | 否 | 发布时间。seed 命令会写入当前时间 |

平台自动字段（`ID`、`BINDID`、`ORGID`、`CREATEUSER`、`CREATEDATE`、`UPDATEUSER`、`UPDATEDATE`、`PROCESSDEFID`、`ISEND`）由平台维护，**不要手工新建**。

## 2. 子表：`BO_EU_MCP_TOOL_DEFINITION`

一条记录 = 一个 MCP 工具。通过平台自动字段 `BINDID` 与主表关联，**不要自建 `RELEASE_ID`**。

| 物理字段名 | 建议控件类型 | 长度 | 必填 | 说明 |
|---|---|---|---|---|
| `ACTION_CODE` | 文本 | 128 | 是 | 工具动作编码，如 `task.list.mine`。**必须在 `McpHandlerRegistry` 里有对应 Java 实现**，否则整个发布版本校验失败 |
| `TOOL_NAME` | 文本 | 128 | 是 | 暴露给 MCP 客户端的工具名。正则 `^[A-Za-z0-9_-]{1,128}$`；不能叫 `aws_gateway_status`（Server 保留名） |
| `DESCRIPTION` | 多行文本 | 500 | 是 | 工具描述，会直接显示给 AI。空值会导致校验失败 |
| `TOOL_VERSION` | 文本 | 20 | 否 | 工具版本，默认 `1`。执行时会与客户端回传版本严格比对，不一致报 `VERSION_MISMATCH` |
| `ENABLED` | 布尔 | — | 是 | 停用行不会下发。建议默认 `1` |
| `INPUT_SCHEMA` | **大文本** | ≥65536 | 是 | 输入 JSON Schema，根类型必须是 `object`。见 §4.2 的关键字限制 |
| `OUTPUT_SCHEMA` | **大文本** | ≥65536 | 否 | 输出 JSON Schema。**留空表示该工具无结构化输出**，Python 侧会改为返回文本块；填了则服务端会校验返回值 |
| `READ_ONLY` | 布尔 | — | 是 | 映射 MCP `readOnlyHint`。只读工具建议 `1` |
| `DESTRUCTIVE` | 布尔 | — | 是 | 映射 `destructiveHint`。**`READ_ONLY=1` 时此处必须为 `0`**，否则校验失败 |
| `IDEMPOTENT` | 布尔 | — | 是 | 映射 `idempotentHint`。只读工具建议 `1` |
| `OPEN_WORLD` | 布尔 | — | 是 | 映射 `openWorldHint`。内部系统工具建议 `0` |
| `PERMISSION_CODE` | 文本 | 64 | 否 | 平台 Permission ID。**留空 = 只要求合法登录会话**，不校验工具级权限 |
| `MAX_PAGE_SIZE` | 整数 | — | 否 | 单页上限，默认 `100`。目前仅 `task.list.mine` 使用 |
| `TIMEOUT_SECONDS` | 整数 | — | 否 | 默认 `20`。**当前代码只读不用**（§2.2） |
| `SORT_NO` | 整数 | — | 否 | 下发顺序，升序。默认 `0` |
| `REMARK` | 多行文本 | 500 | 否 | 备注。seed 命令会写入 |

### 2.1 布尔字段的取值

代码的布尔解析（`McpCapabilityRepository.bool`）接受：`1` / `true` / `yes` / `y`（大小写不敏感），其他一律视为假。
用平台的布尔控件即可；**不要用「是/否」中文文本**，会全部被判为假。

### 2.2 两个「只读不用」的字段

`CHECKSUM` 和 `TIMEOUT_SECONDS` 目前读出后没有任何使用点（详见 `mcp/审查报告.md` D2、F4）。
建上是对的（避免以后改表），但**不要以为填了就生效**。

## 3. 建模工具所需的计划表（读法一，可稍后建）

`01-建模/模型规格协议.md` 定义的 `ModelChangePlan` 要跨多次工具调用存活
（discover → plan → validate → confirm → apply → publish → verify 是 7 次独立调用），
所以计划必须落库，否则无法保证「确认的就是审阅过的那份」。

### 3.1 推荐方案：单表 + JSON + 附件引用

`BO_EU_MCP_MODEL_PLAN`

| 物理字段名 | 类型 | 长度 | 说明 |
|---|---|---|---|
| `PLANID` | 文本 | 36 | 服务端生成 UUID，**唯一索引** |
| `MODELTYPE` | 文本 | 20 | `BO` / `FORM` / `PROCESS` |
| `MODELID` | 文本 | 128 | 平台稳定模型 ID，非实例 ID |
| `MODELNAME` | 文本 | 200 | 便于人工识别，仅展示 |
| `OPERATION` | 文本 | 20 | `CREATE` / `UPDATE` / `DELETE` |
| `BASEVERSION` | 文本 | 100 | 读取基线时的版本或更新时间 |
| `BASECHECKSUM` | 文本 | 64 | 基线完整内容 SHA-256 |
| `DESIREDCHECKSUM` | 文本 | 64 | 目标完整内容 SHA-256 |
| `STATUS` | 文本 | 20 | `PLANNED` / `VALIDATED` / `APPLIED` / `PUBLISHED` / `PARTIAL` / `FAILED` / `STALE_BASELINE` |
| `MODE` | 文本 | 20 | `DRAFT` / `PUBLISH`，默认 `DRAFT` |
| `CONFIRMTOKEN` | 文本 | 64 | 服务端生成，确认时比对 |
| `CONFIRMEDBY` | 文本 | 64 | 确认人 UID |
| `CONFIRMEDAT` | 日期时间 | — | 确认时间 |
| `REQUIRESCONFIRMATION` | 布尔 | — | 删除/改名/类型变更等为真 |
| `BASESNAPSHOTREF` | 文本 | 500 | 基线完整内容存放引用（DC 附件 ID） |
| `DESIREDSNAPSHOTREF` | 文本 | 500 | 目标完整内容存放引用（DC 附件 ID） |
| `CHANGESJSON` | 大文本 | — | `{"payloadVersion","operation","baseVersion","baseChecksum","desired","changes"}`，`changes` 为差异数组 |
| `IMPACTJSON` | 多行文本 | 2000 | `existingData` / `runningInstances` / `cacheRefreshRequired` |
| `WARNINGS` | 多行文本 | 2000 | 警告 |
| `ERRORS` | 多行文本 | 4000 | 校验或应用错误码与消息 |
| `CREATEDBY` | 文本 | 64 | 计划创建人 |
| `APPLIEDAT` | 日期时间 | — | 应用完成时间 |
| `VERIFIEDAT` | 日期时间 | — | 回读验证时间 |

**差异与目标全文都放 `CHANGESJSON`，不需要 DC 附件。** 实测写入 24917 字符正常，
设计器里 `BIGTEXT` 的 `length` 属性不影响物理容量。

但大文本有一个硬约束：本实例的 `BOEngine` 对**非空大文本**强制走 `WorkFlowBigText`，
必须绑定真实流程实例，`_platform.infra` 的 `bigTextInDB=true` 也绕不过去（判断在写入之后）。
所以建计划前必须先建维护视图的流程实例：

```java
ProcessInstance instance = SDK.getProcessAPI().createBOProcessInstance(
        "obj_6bd8cf0a00b1539f8460b73a960ca703", user.getUID(), title);
SDK.getBOAPI().create("BO_EU_MCP_MODEL_PLAN", row, instance, user);
```

`createBOProcessInstance` 的第二个参数是 **uid**，不是 bindId；写成 planId 会报
`账户不存在。uid:<planId>`。行的 `BINDID` 由 `create(boName, bo, instance, user)`
自动写成流程实例 ID，`PROCESSDEFID` 为维护流程定义 ID。

`BASESNAPSHOTREF` / `DESIREDSNAPSHOTREF` 保留给「内容过大、需要外置」的场景，
当前实现不写，留空。

### 3.2 备选：逐条变更建子表（当前未采用）

把 `CHANGESJSON` 拆成子表 `BO_EU_MCP_MODEL_PLAN_ITEM`：

| 物理字段名 | 类型 | 长度 |
|---|---|---|
| `ITEMTYPE` | 文本 | 20（`CHANGE` / `SNAPSHOT`） |
| `MODELTYPE` | 文本 | 20 |
| `MODELID` | 文本 | 128 |
| `PATH` | 文本 | 500 |
| `OPERATION` | 文本 | 20 |
| `FROMVALUE` | 多行文本 | 2000 |
| `TOVALUE` | 多行文本 | 2000 |
| `REASON` | 文本 | 500 |
| `SORTNO` | 整数 | — |

**建议先按 3.1 单表建**，等确实需要按路径审计再拆。手工建表成本差别不小。

## 4. 幂等键表：`BO_EU_MCP_IDEMPOTENCY`

`_execute` 的 `idempotencyKey` 落在这张表里。没有它，重复请求会重复执行写工具。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `KEYHASH` | 文本 64 | 是 | `SHA-256(uid\|actionCode\|idempotencyKey)`，查询键；**建唯一索引** |
| `ACTION_CODE` | 文本 128 | 是 | 工具标识 |
| `REQUEST_ID` | 文本 128 | 是 | 首次占用该键的 `requestId`，用于回报 |
| `OPERATOR` | 文本 64 | 是 | 调用者 uid |
| `EXEC_STATUS` | 文本 16 | 是 | `RUNNING` / `DONE` / `FAILED` |
| `RESPONSEJSON` | 文本 4000 | 否 | 响应 JSON；超过 3800 字符不入库 |
| `RESPONSESTORED` | 文本 1 | 否 | `1` 表示可以重放 |
| `RESPONSEDIGEST` | 文本 64 | 否 | 响应 SHA-256，便于比对 |
| `ELAPSEDMS` | 整数 | 否 | 执行耗时 |
| `ERRORCODE` | 文本 64 | 否 | 失败时的错误码 |

要点：

- **不需要大文本**，用普通「文本 4000」即可，因此**不需要维护视图实例**，用
  `create(boName, bo, bindId, uid)` 就能写。这一点与计划表不同。
- `BINDID` 用独立 UUID，**不要**直接塞 `KEYHASH`：平台 BINDID 列宽有限，64 位十六进制会报
  「长度超长」，随后整条调用会降级为不去重。
- 表不存在时整体降级为不去重，只记一条告警、60 秒内不再探测，所以可以先上线后建表。
- 过期记录用 `confirm=CLEAN_IDEMPOTENCY&before=yyyy-MM-dd` 清理。

## 5. 建模时必须注意的四件事

### 5.1 `BINDID` 是唯一关联方式

主子表关联靠平台自动字段 `BINDID`：

```text
主表 BO_EU_MCP_TOOL_RELEASE.BINDID
   └── 子表 BO_EU_MCP_TOOL_DEFINITION.BINDID（多行）
```

- 用**表单保存主子表**时，平台自动写同一个 `BINDID`；
- 代码取 `release.getBindId()` 后按 `bindId(bindId)` 查子表，**主表记录的 BINDID 为空则直接报错**；
- **不要自建 `RELEASE_ID` 之类的外键字段**，也不要试图手工填 BINDID。

> 注意：`McpTestDataService` 是通过流程实例建立关联（`BINDID` = 流程实例 ID）。
> 如果你用「数据 BO + 表单」手工录入，BINDID 由平台在保存时生成，同样是有效的。
> 两种方式不要混用在同一套数据上。

### 5.2 Schema 字段的容量与关键字限制

- `INPUT_SCHEMA` / `OUTPUT_SCHEMA` 代码上限 **65,536 字符**，必须用**大文本**控件。
  普通「多行文本」通常只到 4000 字符，会在保存时截断，导致 JSON 解析失败。
- 服务端只支持这 17 个关键字：
  `$schema`、`title`、`description`、`default`、`type`、`properties`、`required`、
  `additionalProperties`、`items`、`enum`、`minimum`、`maximum`、`minLength`、
  `maxLength`、`minItems`、`maxItems`
- **不支持**：`pattern`、`format`、`oneOf`、`anyOf`、`allOf`、`not`、`$ref`、`const`、
  `multipleOf`、`exclusiveMinimum`、`exclusiveMaximum`、`patternProperties`、
  `uniqueItems`、`dependentRequired`、`if/then/else`
- `additionalProperties` 只接受布尔值，不接受 schema 对象。

> 写了不支持的关键字，后果不是「这个工具失效」，而是**整个发布版本加载失败、所有工具一起消失**。
> 这是当前最容易踩的坑。

### 5.3 数量与查询约束

| 约束 | 值 | 违反后 |
|---|---|---|
| 单个发布版本的子表行数 | ≤ 500 | `TOO_MANY_CAPABILITIES` |
| `PUBLISHED` 状态的主表记录 | 必须恰好 1 条 | `MULTIPLE_PUBLISHED_RELEASES` / `NO_PUBLISHED_RELEASE` |

主表查询用 `orderByUpdated().desc()`，所以**必须保留平台自动字段 `UPDATEDATE`**（默认就有，别删）。

### 5.4 需要建的索引

| 表 | 字段 | 类型 | 理由 |
|---|---|---|---|
| `BO_EU_MCP_TOOL_RELEASE` | `STATUS` | 普通索引 | 唯一查询条件 |
| `BO_EU_MCP_TOOL_RELEASE` | `UPDATEDATE` | 普通索引 | 排序字段 |
| `BO_EU_MCP_TOOL_DEFINITION` | `BINDID` | 普通索引 | 主子表关联查询（平台通常自动建，需确认） |
| `BO_EU_MCP_TOOL_DEFINITION` | `SORT_NO` | 普通索引 | 排序字段 |
| `BO_EU_MCP_MODEL_PLAN` | `PLANID` | **唯一索引** | 计划幂等与防重 |
| `BO_EU_MCP_IDEMPOTENCY` | `KEYHASH` | **唯一索引** | 幂等键去重（见 §4） |

`ACTION_CODE` / `TOOL_NAME` 的唯一性目前**只在代码内存里校验**（`McpReleaseValidator`）。
如果希望数据库层也挡住重复，可加联合唯一索引 `(BINDID, ACTION_CODE)` 与 `(BINDID, TOOL_NAME)`，
但要注意部分数据库对含 NULL 的联合唯一索引行为不同。建议先只在代码层校验。

## 6. 建完后的自检

按顺序做，任一步失败先修再往下：

1. **BO 已发布**，两张表在设计器里能看到，物理表已生成。
2. **主表插 1 条**：`RELEASE_VERSION` 填任意非空值，`STATUS=PUBLISHED`。
3. **子表插 1 条**，指向 `task.list.mine`，`INPUT_SCHEMA` 至少是
   `{"type":"object","properties":{},"additionalProperties":false}`。
4. **调能力清单**，确认返回 `result=ok` 且 `data.capabilities` 有内容：

```text
POST /r/jd
Content-Type: application/x-www-form-urlencoded; charset=UTF-8

sid=<当前会话>&cmd=com.awspaas.user.apps.tools.mcpserver_capabilities
```

5. **调执行**，确认工具能跑通：

```text
POST /r/jd
Content-Type: application/x-www-form-urlencoded; charset=UTF-8

sid=<当前会话>&cmd=com.awspaas.user.apps.tools.mcpserver_execute
&actionCode=task.list.mine&version=1
&requestId=<uuid>&idempotencyKey=<uuid>&payload={"page":1,"pageSize":10}
```

6. **接 Python 侧**，`MCP Endpoint` 起来后看 `/health` 的 `connected` 与 `toolCount`。

若第 4 步报错，按 `errorCode` 定位：

| errorCode | 含义 | 处理 |
|---|---|---|
| `NO_PUBLISHED_RELEASE` | 没有 `STATUS=PUBLISHED` 的主表记录 | 检查状态值大小写 |
| `MULTIPLE_PUBLISHED_RELEASES` | 有多条已发布 | 只保留一条 |
| `INVALID_CONFIGURATION` | 字段空、schema 解析失败、含不支持的关键字、类型不是 object | 看 `msg` 里的具体字段 |
| `UNAUTHENTICATED` | `sid` 无效或过期 | 重新取会话 |

## 7. 与代码的对应关系

| 本文内容 | 代码位置 |
|---|---|
| 字段名常量 | `config/McpBoFields.java` |
| 布尔解析规则 | `repository/McpCapabilityRepository.bool()` |
| 数量上限 | `repository/McpCapabilityRepository`（`MAX_TOOLS_PER_RELEASE`、`MAX_RELEASE_MATCHES`） |
| Schema 关键字白名单与长度 | `service/JsonSchemaService.SUPPORTED_KEYWORDS`、`MAX_SCHEMA_LENGTH` |
| 名称格式与保留名 | `service/McpReleaseValidator` |
| 状态值 | `McpBoFields.STATUS_DRAFT / STATUS_PUBLISHED / STATUS_DISABLED` |
| 当前已实现的 actionCode | `handler/McpHandlerRegistry` 注册的 `ListMyTasksHandler`、`GetProcessStatusHandler` |

资料核对日期：以仓库当前代码为准；`CHECKSUM` 与 `TIMEOUT_SECONDS` 的生效性待产品侧确认。
