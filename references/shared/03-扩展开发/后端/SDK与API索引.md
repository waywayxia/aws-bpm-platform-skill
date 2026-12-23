# SDK 与 API 索引

本文依据官方“开发者指南 → API 架构 → 后端 Java API → Java SDK API”整理，作为后端扩展查找平台 API 的入口。

> **6.3GA 提示**：本文按 V7.2.1 JavaDoc 整理。**6.3GA 缺少 9 个 SDK 入口**——
> `getAuditAPI()`、`getORGImportAPI()`、`getORGExportAPI()`、`getMSAAPI()`，以及
> `getAIAgentAPI()`、`getAIChainAPI()`、`getAIDataAPI()`、`getAIPluginAPI()`、`getAIToolAPI()`；
> 另缺 `getAIRuleAPI(String)`、`getDataflowAPI(String)` 两个带参重载。
> 用到这些入口的代码在 6.3 无法编译。完整对照与证据见 [6.3GA开发差异.md](../6.3GA开发差异.md) §3。

> 第三方浏览器单点接入见 [6.3GA 单点登录](../../04-集成与数据/单点登录.md)：使用认证插件校验外部身份后，由平台建立会话。它与MCP后台SID引导、全局登录适配器分别选型。

## 1. SDK 的定位

AWS PaaS 后端 Java API 支持四种技术栈：

| 技术栈 | 适用位置 | 鉴权 / 返回结果 |
|---|---|---|
| Java SDK API | AWS PaaS Server 端、本地应用扩展 | 原生本地调用；返回 Java 对象 |
| Web API | 外部 HTTP 调用 | `access_key/secret`；按 `format` 返回 JSON 或 XML |
| RESTful API | 外部 HTTP 调用 | `access_key/secret`；按接口契约返回 |
| SOAP API | 外部 SOAP 调用 | 用户名/口令；标准 API 返回 XML |

Java SDK 是 HTTP/SOAP API 的后端实现，适用于 AWS PaaS 本地开发者调用。它不是给异构外部系统直接调用的远程客户端。

## 2. 包与部署位置

官方提供的大部分本地 API 封装在：

```text
%AWS-HOME%/bin/lib/aws-sdk-local.jar
```

开发者编译自己的扩展 JAR 后，必须放到**流程模型所属应用**的资源目录：

```text
%AWS-HOME%/apps/install/%appId%/lib
```

AWS 应用容器为每个 App 分配独立的 ClassLoader。类未被识别时，先检查 App ID、依赖版本、包名、JAR 位置和应用重载状态。

## 3. 调用入口与前置条件

绝大多数 API 通过 `com.actionsoft.sdk.local.SDK` 的静态方法获取：

```java
import com.actionsoft.bpms.server.UserContext;
import com.actionsoft.bpms.bpmn.engine.model.run.delegate.ProcessInstance;
import com.actionsoft.sdk.local.SDK;
import com.actionsoft.sdk.local.api.ProcessExecuteQuery;

UserContext user = UserContext.fromUID("admin");
ProcessInstance processInst = SDK.getProcessAPI()
    .createProcessInstance("proc_def_id", user.getUID(), "流程标题");
ProcessExecuteQuery execution = SDK.getProcessAPI().start(processInst);
```

调用前检查：

- 按方法签名传入合法 `UserContext` 或经过鉴权和校验的 UID；不能伪造用户上下文，也不能直接信任前端传来的账号。
- 查询 API 先设置查询条件，再调用 `list()` 或 `listPage()`。
- 只调用当前版本官方 JavaDoc 或 `aws-api-doc` 明确提供的方法，不根据类名猜测方法。
- 所有 API 异常都应按类型处理；BO 操作、权限、对象不存在和 BPMN 业务错误不要混为一谈。

## 4. 常用 API 索引

### 流程与任务

| SDK 入口 | 返回接口 | 用途 |
|---|---|---|
| `SDK.getProcessAPI()` | `ProcessAPI` | 流程实例创建、启动、挂起、恢复、终止、取消和删除等控制 |
| `SDK.getTaskAPI()` | `TaskAPI` | 任务完成、转办、回退、加签等控制 |
| `SDK.getProcessQueryAPI()` | `ProcessQueryAPI` | 流程实例列表和分页查询 |
| `SDK.getTaskQueryAPI()` | `TaskQueryAPI` | 当前任务列表和分页查询 |
| `SDK.getHistoryTaskQueryAPI()` | `HistoryTaskQueryAPI` | 历史任务查询 |
| `SDK.getManagementAPI()` | `ManagementAPI` | 流程运行管理 |
| `SDK.getDelegationAPI()` | `DelegationAPI` | 任务委托 / 代理凭证 |
| `SDK.getRepositoryAPI()` | `RepositoryAPI` | 模型资源库访问；与内置模型 Cache 的选型见[模型数据访问](./模型数据访问.md) |

示例：

```java
ProcessQueryAPI query = SDK.getProcessQueryAPI();
List<ProcessInstance> instances = query
    .processDefId("proc_def_id")
    .unfinished()
    .listPage(0, 50);
```

### BO、表单与文件

| SDK 入口 | 返回接口 | 用途 |
|---|---|---|
| `SDK.getBOAPI()` | `BOAPI` | BO 创建、更新、删除和单条操作 |
| `SDK.getBOAPI().query(boName)` | `BOQueryAPI` | BO 详情、条件、列表和分页查询 |
| `SDK.getBOAPI().query(boName).copyTo(...)` | `BOCopyAPI` | 从当前 BO 查询结果进入复制操作 |
| `SDK.getFormAPI()` | `FormAPI` | 表单访问和操作 |
| `SDK.getDCAPI()` | `DCAPI` | 文件 / 文档中心存储 |
| `SDK.getDictAPI()` | `DictAPI` | 基础字典 |

V7.2.1 的 `SDK` 类没有 `getBOQueryAPI()` 和 `getBOCopyAPI()`；这两个接口分别从 `BOAPI.query(...)` 和 `BOQueryAPI.copyTo(...)` 进入。扩展代码读取其他业务数据时使用 `BOQueryAPI` 或 `BOAPI`，不要直接更新流程实例表、任务表、轨迹表来“修复”运行状态。

### 组织、权限与门户

| SDK 入口 | 返回接口 | 用途 |
|---|---|---|
| `SDK.getORGAPI()` | `ORGAPI` | 用户、部门、角色、团队等组织数据 |
| `SDK.getORGExportAPI()` | `OrgExportAPI` | 组织数据导出 |
| `SDK.getORGImportAPI()` | `OrgImportAPI` | 组织数据导入 |
| `SDK.getPermAPI()` | `PermAPI` | 权限控制和 BO 操作权限校验 |
| `SDK.getPortalAPI()` | `PortalAPI` | Session/Token、门户导航、个人配置和反馈页面 |
| `SDK.getDelegationAPI()` | `DelegationAPI` | 任务委托 / 代理 |

参与者解析和数据权限是不同问题：前者查组织与流程规则，后者查权限配置和 API 鉴权结果。

`UserContext` 不从 `PortalAPI` 获取。已登录请求使用 `UserContext.fromSessionId(sid)`，后台内部逻辑可对经过鉴权的账号使用 `UserContext.fromUID(uid)`。完整边界见[组织权限与身份API.md](./组织权限与身份API.md)。

### 平台公共服务

| SDK 入口 | 返回接口 | 用途 |
|---|---|---|
| `SDK.getAppAPI()` | `AppAPI` | App 应用服务 |
| `SDK.getAMCAPI()` | `AMCAPI` | 应用管理控制台服务 |
| `SDK.getConfAPI()` | `ConfAPI` | 平台配置 |
| `SDK.getLogAPI()` | `LogAPI` | 运行日志 |
| `SDK.getAuditAPI()` | `AuditAPI` | 审计日志 |
| `SDK.getI18NAPI()` | `I18NAPI` | 多语言 |
| `SDK.getJobAPI()` | `JobAPI` | 定时器创建、参数、状态及调度管理；见[定时任务](./定时任务.md) |
| `SDK.getSLAAPI()` | `SLAAPI` | SLA 监控与告警 |
| `SDK.getNotificationAPI()` | `NotificationAPI` | 通知消息 |
| `SDK.getRuleAPI()` | `RuleAPI` | 规则执行 |
| `SDK.getPlatformAPI()` | `PlatformAPI` | 平台基础服务 |
| `SDK.getMSAAPI()` | `MSAAPI` | 微服务 |

运行日志与审计日志用途不同：诊断使用 `LogAPI`，合规追溯使用 `AuditAPI`，不要互相替代。

### CC 与服务编排

| SDK 入口 | 用途 |
|---|---|
| `SDK.getCCAPI()` | 获取 AWS CC 连接中心，再取得具体连接器 |
| `SDK.getDataflowAPI(dataflowId)` | 获取指定服务编排 API |

常见 CC 子连接器包括 `EsAPI`、`HttpAPI`、`RDSAPI`、`SOAPAPI`、`DataServiceAPI`、`MongoDBAPI`、`ZooKeeperAPI`、`KafkaAPI` 和 `LDAPAPI`。获取路径必须是“先 `CCAPI`，再子连接器”，不能跳过连接中心。已用实际项目确认的调用方式见 [CC外部数据源](./CC外部数据源.md)、[CC HTTP与SOAP调用](./CC-HTTP与SOAP调用.md) 和 [CC数据服务调用](./CC数据服务调用.md)。

### AI 与流程资产库

| SDK 入口 | 用途 |
|---|---|
| `SDK.getAIAgentAPI()` | AI 智能助理 |
| `SDK.getAIChainAPI()` | AI 智能链 |
| `SDK.getAIDataAPI()` | 知识库和向量检索 |
| `SDK.getAIPluginAPI()` | AI 插件 |
| `SDK.getAIRuleAPI(ruleId)` | 指定 AI 规则 |
| `SDK.getAIToolAPI()` | AI 工具 |
| `SDK.getPALDiagramQueryAPI()` | 流程资产库图形文件查询 |
| `SDK.getPALMethodQueryAPI()` | 流程资产库建模方法查询 |
| `SDK.getPALPermAPI()` | 流程资产库权限查询 |
| `SDK.getPALPublishAPI()` | 流程资产库文件发布 |
| `SDK.getPALRepositoryQueryAPI()` | 流程资产库文件查询 |

### Agent 高频专题

| 专题 | 内容 |
|---|---|
| [DBSql数据库操作.md](./DBSql数据库操作.md) | 参数化 SQL、查询、写入、对象映射、批处理与连接事务 |
| [App属性与运行配置.md](./App属性与运行配置.md) | `AppAPI` 属性、应用上下文、状态检查和配置安全边界 |
| [常用工具与平台只读缓存.md](./常用工具与平台只读缓存.md) | 字符串、日期、UUID、组织模型 Cache 与流程定义辅助工具 |
| [事务与异常.md](./事务与异常.md) | 跨 JDBC、引擎、BO、附件和外部系统的事务与失败处理规则 |
| [模型数据访问.md](./模型数据访问.md) | `RepositoryAPI` 与流程、表单、BO 内置模型 Cache |
| [运行时实例与BO对象.md](./运行时实例与BO对象.md) | 任务、历史任务、流程实例和 BO 数据行的常用方法与关联关系 |
| [流程执行结果.md](./流程执行结果.md) | `ProcessExecuteQuery`、活动/历史任务和单次执行轨迹；`ProcessTrackingAPI` 的当前限制 |
| [组织权限与身份API.md](./组织权限与身份API.md) | `UserContext`、`ORGAPI`、`PermAPI`、`PortalAPI` |
| [表单文件与字典API.md](./表单文件与字典API.md) | `FormAPI`、`DCAPI`、`DictAPI` |

`ProcessExecuteQuery` 没有 SDK getter，由 `ProcessAPI.start(...)`、`TaskAPI.completeTask(...)` 等引擎操作返回。V7.2.1 的 `ProcessTrackingAPI` 没有公开方法，`SDK` 也没有 `getProcessTrackingAPI()`，不得虚构调用入口。

## 5. 七个核心业务 API

以下接口位于 `com.actionsoft.sdk.local.api`。本节根据 AWS PaaS V7.2.1 JavaDoc（更新日期 2026-07-21）提炼，覆盖 BO 业务表、流程实例、活动任务和历史任务的主要读写入口。

这些 API 不是平台物理表的通用 CRUD：

| 数据对象 | 创建/修改/删除入口 | 查询入口 |
|---|---|---|
| BO 业务记录 | `BOAPI` | `BOAPI` 单条读取、`BOQueryAPI` 条件查询 |
| 流程实例 | `ProcessAPI` | `ProcessQueryAPI` |
| 活动任务 | `TaskAPI` | `TaskQueryAPI` |
| 历史任务 | 由流程引擎流转产生；不要直接改历史表 | `HistoryTaskQueryAPI` |

流程和任务的“修改/删除”必须调用引擎 API，让平台同时维护状态、轨迹、事件、业务数据和关联实例。禁止直接操作 WFC/H 表代替 `ProcessAPI` 或 `TaskAPI`。

### 5.1 BOAPI：BO 记录操作

入口：

```java
BOAPI boAPI = SDK.getBOAPI();
```

`BOAPI` 提供 BO 表记录的增删改查、附件字段操作和字段值差异历史。常用方法族：

| 方法族 | 用途 | 关键区别 |
|---|---|---|
| `create(...)` | 新增由流程实例或仅存储实例驱动的 BO 记录；支持单条、批量及 `Connection` 重载 | 可传 `ProcessInstance + UserContext`，或 `bindId + createUserUid` |
| `createDataBO(...)` | 新增纯数据型 BO 记录；支持单条、批量及 `Connection` 重载 | 用于数据迁移、查询和利用，不能由流程实例或仅存储实例驱动 |
| `get(boName, boId)` | 按 BOID 取一条 `BO` | 未查到返回 `null` |
| `get(boName, boId, fieldName)` | 按 BOID 取指定字段值 | 未查到返回 `null` |
| `getByProcess(...)` | 按流程实例 ID 取主表记录或指定字段 | 适用于流程表单主表 |
| `getByKeyField(...)` | 按唯一字段取一条主表记录 | 只适合能保证唯一的字段 |
| `query(...)` | 创建 `BOQueryAPI` | 默认不加载大文本；可显式传 `loadBigText` 或字段列表 |
| `update(...)` | 按 `BO` 中的记录 ID 更新 | 支持复用 `Connection` |
| `updateByBindId(...)` | 按 `bindId` 更新记录 | 一个重载要求 `recordData` 已设置 `bindId`；另一个更新单字段 |
| `updateByWhere(...)` | 根据条件 Map 批量更新字段 | 影响范围由条件决定，调用前必须限制条件并校验影响行数 |
| `remove(...)` | 按 BOID 删除一条记录 | 支持复用 `Connection` |
| `removeByBindId(...)` | 删除与指定流程实例关联的 BO 记录 | 可能删除多条，属于高风险操作 |
| `getFiles/getFile/getFileDCContext` | 查询附件元数据、读取文件流、取得 DC 上下文 | 无附件时 `getFiles` 返回 `null`；文件不存在时 `getFile` 返回 `null`，输入流由调用方关闭 |
| `upFile/removeFile/removeFiles/copyFileTo` | 上传、更新、删除或复制附件 | `upFile` 的附件 ID 非空时执行更新；删除不能靠清空 BO 字段值代替 |
| `createValueHistory/queryHistoryValue...` | 写入或查询字段值差异历史 | 批量方法参数 Map 的键名必须按 JavaDoc 契约提供 |
| `serviceName(...)` | 指定服务内核名称 | 返回当前 `BOAPI`，支持链式调用 |

新增记录示意：

```java
BO record = new BO();
record.set("S1", "0001");
record.set("S2", 100);

int affected = SDK.getBOAPI().create(
    "BO_TABLE_NAME",
    record,
    processInst,
    userContext
);

// create 成功后，平台会把新 BOID 回填到 record，可通过 record.getId() 读取。
```

JavaDoc 的重要约束：

- `create` 时，`BO` 中未赋值的字段会按空值处理。需要字段默认值时，调用方应先处理默认值；默认值为 AT 公式时先解析再赋值。
- 大文本字段经 `create/update` 赋值时，内容需要用 `<p></p>` 包裹。
- `create/update/remove` 返回影响记录数；不能只判断“未抛异常”，还应验证影响数量。
- 传入 `Connection` 的重载用于加入调用方明确控制的事务；连接生命周期和提交/回滚必须遵守项目事务约定。
- `remove`、`removeByBindId`、`removeFile(s)` 是真实删除操作，必须先鉴权、确认目标和记录审计信息。
- BO 附件的 `FormFileModel` 构造、查询、读取、上传、更新、复制和删除示例见 [表单文件与字典API](./表单文件与字典API.md#3-boapi表单附件字段)。

[BOAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/BOAPI.html)

`BO` 对象的 `get/getString/getBindId/getModel` 等已核对方法、与 BO 模型的区别及运行时待验证行为见 [运行时实例与BO对象.md](./运行时实例与BO对象.md)。

### 5.2 BOQueryAPI：BO 条件查询

入口不是 `SDK.getBOQueryAPI()`，而是：

```java
BOQueryAPI query = SDK.getBOAPI().query("BO_TABLE_NAME");
```

`BOQueryAPI extends Query<BOQueryAPI, BO>`，除自身方法外，还继承以下通用查询能力：

```text
addQuery, addQuerySqlWhere, arrayArgs, asc, connection, count,
countSql, desc, detail, getConnection, list, listPage, orderBy, sql
```

| 方法 | 用途 |
|---|---|
| `detailById(id)` / `detailByField(id, fieldName)` | 按 BOID 读取整条记录或单字段 |
| `detailByBindId(bindId)` | 按流程实例 ID 读取主表记录 |
| `detailByBindId(bindId, fieldName)` | 按流程实例 ID 读取指定字段 |
| `bindId(...)` / `processDefId(...)` | 限定流程实例或流程模型相关数据 |
| `createBefore/After(...)` | 按创建时间过滤 |
| `updateBefore/After(...)` | 按更新时间过滤 |
| `finished()` / `unfinished()` | 按所属流程是否完成过滤 |
| `orderByCreated/Updated().asc()/desc()` | 按创建或更新时间排序 |
| `copyTo(...)` | 进入 `BOCopyAPI`，把当前单条或批量查询结果复制到目标 BO |
| `getBOEngine()` | 取得处理当前查询器的 BO 引擎对象；业务代码通常不需要直接使用 |

```java
List<BO> rows = SDK.getBOAPI()
    .query("BO_TABLE_NAME")
    .bindId(processInstId)
    .orderByCreated()
    .desc()
    .listPage(0, 20);
```

流程关联 BO 记录的 `BINDID` 字段对应 `ProcessInstance.getId()`，不同于 BO 记录自身的 ID；对象层的说明见 [运行时实例与BO对象.md](./运行时实例与BO对象.md)。

查询规则：

- `SDK.getBOAPI().query(boName)` 默认不加载大文本字段；需要时使用 `query(boName, true)`，或用字段列表重载只取必要字段。
- 列表查询必须设置明确条件并优先使用 `listPage`；不要无条件 `list()` 拉取大表。
- `sql/addQuerySqlWhere/countSql` 属于底层 SQL 能力。SQL 结构只能来自可信代码，动态值通过当前版本提供的参数机制传入，禁止拼接用户输入。
- `connection(...)` 会让查询进入指定连接的事务视图，不能在查询器之外提前关闭连接。

[BOQueryAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/BOQueryAPI.html)

### 5.3 BOCopyAPI：复制查询结果

`BOCopyAPI` 不是从 `SDK` 直接取得，而是由一个已经限定范围的 `BOQueryAPI` 创建：

```java
BOQueryAPI source = SDK.getBOAPI()
    .query("BO_SOURCE")
    .bindId(sourceBindId);

BOCopyAPI copy = source.copyTo("BO_TARGET", targetBindId);
copy.addMapping("SOURCE_FIELD", "TARGET_FIELD");
copy.addNewData("IMPORT_SOURCE", "workflow");
copy.exec();
```

实际项目确认的组合能力：

| 方法 | 用途 |
|---|---|
| `BOQueryAPI.copyTo(targetBoName, targetBindId)` | 指定目标 BO 和目标 `BINDID`，进入复制构建器 |
| `addMapping(sourceField, targetField)` | 源、目标字段名不一致时增加字段映射 |
| `addNewData(targetField, value)` | 为所有目标记录补充或覆盖固定字段值 |
| `exec()` | 执行复制；此前只是在构造复制计划 |

复制前必须让源查询具有明确条件。无条件 `query(boName).copyTo(...)` 可能复制整张表；`bindId` 也可能命中多条子表记录，这在批量复制中是正常现象，但必须符合业务预期。

边界：

- `targetBindId` 是目标记录应关联的流程实例 ID 或业务容器 ID，不是目标 BOID。
- 字段映射和目标字段名必须来自模型或可信代码，不能由请求直接指定。
- `addNewData` 会改变复制后的值；同一字段同时自动同名复制、映射和补值时，覆盖顺序应在目标版本验证。
- 复制 BO 数据不等于复制附件实体；附件是否随字段复制必须单独验证，明确需要时使用 `BOAPI.copyFileTo(...)`。
- `exec()` 的返回值、批量失败行为和事务边界以目标版本 JavaDoc/实测为准；不要假设部分失败会自动全部回滚。
- 重试前应判断目标数据是否已存在，避免同一批源数据重复插入。

### 5.4 ProcessAPI：流程实例生命周期

入口：`SDK.getProcessAPI()`。

| 方法族 | 用途 | 注意事项 |
|---|---|---|
| `createProcessInstance(...)` | 创建常规流程实例 | 创建和启动是两步；返回 `ProcessInstance` |
| `createShortProcessInstance(...)` | 创建系统集成类短流程实例 | 可携带业务主键、标题和变量 |
| `createBOProcessInstance(...)` | 创建仅存储实例 | 适用于 DW 等不由常规流程执行驱动的场景 |
| `createSubProcessInstance(...)` | 根据调用活动任务创建子流程 | 必须传正确的父调用任务实例 ID |
| `createEAIProcessInstance(...)` | 创建由外部系统管理的 EAI 实例 | 不由本地工作流引擎驱动 |
| `start/startById/startByBusinessKey` | 启动已创建实例 | 返回 `ProcessExecuteQuery`，可检查引擎执行结果 |
| `startByMessage/signalStartEventReceived` | 通过消息或信号开始事件启动/匹配流程 | `corelation`、业务主键和 payload 语义以模型配置为准 |
| `getInstanceById/BusinessKey` | 读取单个流程实例 | 未找到时必须处理 `null` |
| `query()` | 进入 `ProcessQueryAPI` | 也可直接用 `SDK.getProcessQueryAPI()` |
| `suspend/resume` | 挂起或恢复流程实例 | 挂起期间实例暂停执行 |
| `cancel` | 取消并补偿流程实例 | 与 `terminate`、`delete` 语义不同 |
| `terminate/terminateExpired` | 终止流程实例 | 不等同于物理删除全部关联数据 |
| `delete` | 删除流程实例及相关子流程、业务数据、控制数据和变量 | 影响范围最大，必须显式授权和审计 |
| `restart` / `restartById` | 6.3GA 工作列表“撤销”使用 `restartById`，重办回起草 | [实测](../../02-流程引擎/流转控制.md#收回撤销与终止)保留费用数据与意见，旧轮任务历史不再从同一查询返回 |
| `reactivate` | 从目标活动重新激活已结束实例 | 可选择是否清理历史，必须谨慎 |
| `getVariable(s)/setVariable(s)` | 读取或设置流程变量 | 支持实例 ID、业务主键、实例对象及 scope 重载 |
| `createVariable(...)` | 给流程模型创建流程变量 | 这是模型级变更，不是实例变量赋值 |
| `setTitle/setExtParameter/setIoX/setTrash/setAiAgentInstId` | 修改实例标题、扩展参数、分类或标记 | 扩展参数最多 8 个 |
| `isEndById/isEndByBusinessKey` | 判断实例是否已结束 | 只读状态查询；不要为了取得 `ProcessExecuteQuery.isProcessEnd()` 而先完成任务 |
| `isSuspendById/isSuspendByBusinessKey` | 判断实例是否挂起 | 参数分别为流程实例 ID 或业务主键 |
| `isRestart/isRestartById/isRestartByBusinessKey/isTrash` | 判断重启或回收站状态 | 按准确方法签名传实例、实例 ID 或业务主键 |
| `getComments/getHistoryParticipants/getCountOfActiveTask` | 查询留言、历史参与者和活动任务数量 | 不替代列表查询 API |
| `remindMail` | 向当前办理者发送催办邮件 | 依赖账户邮箱配置 |

常规创建与启动：

```java
ProcessAPI processAPI = SDK.getProcessAPI();

ProcessInstance processInst = processAPI.createProcessInstance(
    processDefId,
    uid,
    title
);

ProcessExecuteQuery execution = processAPI.start(processInst);
```

不要把 `cancel`、`terminate` 和 `delete` 当同义词。尤其 `delete` 会连同嵌套子流程以及相关业务/控制数据一起删除，调用前必须解析出确切实例并再次校验权限、状态和业务范围。

[ProcessAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/ProcessAPI.html)

### 5.5 ProcessQueryAPI：流程实例查询

入口：

```java
ProcessQueryAPI query = SDK.getProcessQueryAPI();
// 或 SDK.getProcessAPI().query()
```

`ProcessQueryAPI extends Query<ProcessQueryAPI, ProcessInstance>`。除通用的 `addQuery`、`count`、`list`、`listPage`、`orderBy`、`asc/desc` 等能力外，主要条件包括：

| 条件组 | 方法 |
|---|---|
| 单条详情 | `detailById(...)`、`detailByBusinessKey(...)` |
| ID 集合 | `ids(...)`、`keys(...)` |
| 状态 | `activeProcess`、`started`、`unStarted`、`finished`、`unfinished`、`suspendedProcess`、`terminatedProcess`、`canceledProcess` |
| 类型 | `process`、`nonProcess`、`subProcess`、`existSubProcess` |
| 模型/应用 | `processDefId`、`processDefVerId`、`processGroupId(s)`、`noneProcessGroupIds`、`appId` |
| 父子关系 | `parentProcessInstId`、`parentTaskInstId`、`processProfileId` |
| 创建/完成时间 | `createdBefore/After`、`finishedBefore/After` |
| 创建人和文本 | `createBy`、`title/titleLike`、`remark/remarkLike` |
| 分类和保密级别 | `IOR/IOBD/IOS/IOC`、`securityLevel`、`lessThanSecurityLevel` |
| 排序 | `orderByCreateTime`、`orderByStartTime`、`orderByProcessDefId`、`orderByProcessDefVerId`，之后接 `asc/desc` |

```java
List<ProcessInstance> processes = SDK.getProcessQueryAPI()
    .processDefId(processDefId)
    .unfinished()
    .orderByCreateTime()
    .desc()
    .listPage(0, 50);
```

当前 V7.2.1 JavaDoc 中 `started()` 和 `unStarted()` 的返回类型显示为实现类 `ProcessQueryAPIImpl`，其他过滤方法通常返回接口 `ProcessQueryAPI`。不要在业务代码中主动依赖实现类；链式调用是否受该返回类型影响，应以项目依赖编译结果为准。

[ProcessQueryAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/ProcessQueryAPI.html)

### 5.6 TaskAPI：任务实例操作

入口：`SDK.getTaskAPI()`。

| 方法族 | 用途 | 注意事项 |
|---|---|---|
| `getInstanceById/getTaskInstance` | 读取任务 | `getTaskInstance` 先查活动任务，未找到再查历史任务 |
| `getTaskInstanceOfHistory` | 读取已结束历史任务 | 返回 `HistoryTaskInstance` |
| `query/queryHistory` | 进入活动或历史任务查询器 | 也可从 `SDK` 直接取得查询 API |
| `completeTask/completeTaskAll` | 完成单个任务或节点全部任务，可同时提交变量 | 返回 `ProcessExecuteQuery`；`isBranch/isBreakUserTask` 需按模型场景使用 |
| `claimTask/unclaimTask/receiveTask` | 认领、交回或接收抢先办理任务 | 先检查任务是否支持相应行为 |
| `delegateTask` | 转交本条待办 | 6.3GA 保留任务 ID，区别于工作台范围委托，见[三部门实测](../../02-流程引擎/流转控制.md#转办委托与加减签) |
| `migrateTask/migrateHistoryTask` | 批量迁移活动或历史任务执行人 | JavaDoc说明内部使用事务；仍应限制范围并审计 |
| `rollbackTask` | 回退到目标节点 | 可控制是否补偿 |
| `jumpActivity` | 跳过模型规则直接到目标节点 | 高风险，会改变正常执行路径 |
| `isUndoTask` / `undoTask` | 检查并收回本人原已办任务 | 6.3GA 被收回的下游任务进入 `cancel`，原已办保留 `complete`。后续已办时资格检查可能抛异常 |
| `cancelTask/cancelTaskAll` | 取消任务或节点全部任务 | 包含子流程时一并取消 |
| `deleteTask/deleteOtherTask` | 删除任务并以 `delete` 状态转入历史表 | 与取消、完成不同 |
| `suspend/resume` | 挂起或激活任务 | 只对适用状态调用 |
| `createUserTaskInstance/addUserTaskInstance` | 创建或追加人工任务 | 多实例顺序、发起节点等存在限制 |
| `createUserAdHoc/CCTask/NotifyTask/ClaimTaskInstance` | 创建动态、传阅、通知或公共认领任务 | 多参与者通常以空格分隔，返回列表 |
| `createServiceTaskInstance/createCallActivityTaskInstance` | 创建服务任务或外部子流程任务 | 需要正确的父任务和目标节点定义 ID |
| `createEAI.../completeEAI.../deleteEAI...` | 管理外部系统驱动的 EAI 任务 | 不由本地引擎自动驱动 |
| `getParticipants...` | 解析路由配置的参与者、候选人或执行人 | 返回账户字符串，不等同于数据权限校验 |
| `setComment/commitComment/getCommentOfTemp` | 暂存或正式提交审批留言 | `commitComment` 写入历史记录 |
| `setTitle/setSummary/setPriority/setDueTime/setExtParameter/setIoX` | 更新活动任务展示或扩展属性 | 部分方法只允许活动待办 |
| `signalEventReceived/messageEventReceived` | 向中间捕获/边界事件投递信号或消息 | 可能结束等待任务并继续流程 |
| `simulationNextPath/simulation2End` | 模拟可能的后继路径 | 不产生实例数据，不触发非路由业务事件 |

#### 按任务 ID 读取办理者

`SDK.getTaskAPI().getTaskInstance(taskInstId)` 返回 `TaskInstance`：先查活动任务，未命中再查历史任务；两处均未命中返回 `null`。已确定只查历史任务时可用 `getTaskInstanceOfHistory(taskInstId)`，避免先查活动任务。不要把 `getParticipants...`（计算节点路由参与者）当成读取**已有任务**办理人的方法。

| 任务对象方法 | 含义 | 容易混淆的点 |
|---|---|---|
| `getTarget()` | 执行人账户名；适用于人工任务和 EAI 外部任务 | 查询某条已有任务的指派/执行账户时使用，不是姓名 |
| `getOwner()` | 创建人账户名；EAI 任务可能是外部系统简称 | 不是办理者 |
| `getDelegateUser()` | 如果由委托代理人执行，返回代理人账户；否则为空串 | 不替代 `getTarget()`；需区分指派人和代理操作人 |
| `isHistoryTask()` | 是否为已结束的历史任务 | 历史任务仍继承 `TaskInstance` 的上述方法 |

```java
TaskInstance task = SDK.getTaskAPI().getTaskInstance(taskInstId);
String targetUid = task == null ? "" : task.getTarget();
```

这里的“办理者”限定为 `getTarget()` 表示的任务执行人账户。若业务要查询“实际点击完成的账号”、委托代理记录、候选人或公共池尚未认领时的潜在办理人，不能直接把 `getTarget()` 等同于这些概念；应按相应任务状态和审计数据另行确定。

完成任务示意：

```java
ProcessExecuteQuery execution = SDK.getTaskAPI().completeTask(
    taskInstId,
    vars,
    uid
);
```

`completeTask`、`rollbackTask`、`jumpActivity`、`undoTask`、`cancelTask` 和 `deleteTask` 都会改变引擎状态。调用前至少校验任务当前状态、实际办理人、目标节点、幂等键和业务权限，并保存可审计的操作原因。

[TaskAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/TaskAPI.html)

[TaskInstance JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bpmn/engine/model/run/delegate/TaskInstance.html) · [HistoryTaskInstance JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bpmn/engine/model/run/delegate/HistoryTaskInstance.html)

更多任务/历史任务字段，以及流程实例和 BO 数据行的对象速查见 [运行时实例与BO对象.md](./运行时实例与BO对象.md)。

### 5.7 TaskQueryAPI：活动任务查询

入口：

```java
TaskQueryAPI query = SDK.getTaskQueryAPI();
// 或 SDK.getTaskAPI().query()
```

`TaskQueryAPI extends Query<TaskQueryAPI, TaskInstance>`，用于查询当前活动任务表。主要条件：

| 条件组 | 方法 |
|---|---|
| 单条详情 | `detailById`、`detailByOuterId` |
| 人员 | `target`（执行人）、`owner`（创建人） |
| 流程关系 | `processInstId`、`processBusinessKey`、`processDefId`、`processDefVerId`、`processGroupId(s)`、`parentTaskInstId` |
| 节点和类型 | `activityDefId`、`activityType`、`taskState`、`scopeId` |
| 工作任务 | `userTask`、`userTaskOfWorking`、`userTaskOfNotification`、`nonUserTask`、`eaiTask`、`asyncTask` |
| 状态 | `activeTask`、`suspendedTask`、`erroredTask`、`delayTask`、`monitorTask`、`remindTask` |
| 认领/委托 | `claimToDepartment/Role/Team`、`claimToAdministrator`、`supportClaimTask`、`supportDelegateTask` |
| 时间与排序 | `beginBefore/After`、`orderByBeginTime/Priority/Title`，排序条件后接 `asc/desc` |
| 扩展字段 | `ext1` 至 `ext6` 及对应 `Like` 方法 |
| 分类和保密级别 | `IOR/IOBD/IOS/IOC`、`securityLevel`、`lessThanSecurityLevel` |
| 其他 | `appId`、`ids`、`read`、`filterTrash`、`serviceName` |

```java
List<TaskInstance> tasks = SDK.getTaskQueryAPI()
    .target(uid)
    .userTaskOfWorking()
    .activeTask()
    .orderByBeginTime()
    .desc()
    .listPage(0, 50);
```

`supportClaimTask(uid)` 会把公共池中该用户可认领的任务合并进结果，`supportDelegateTask()` 会合并可代理的委托任务；开启后查询语义不再只是“直接分配给 target 的任务”，调用方应明确告诉上层。

[TaskQueryAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/TaskQueryAPI.html)

### 5.8 HistoryTaskQueryAPI：历史任务查询

入口：

```java
HistoryTaskQueryAPI query = SDK.getHistoryTaskQueryAPI();
// 或 SDK.getTaskAPI().queryHistory()
```

`HistoryTaskQueryAPI extends Query<HistoryTaskQueryAPI, HistoryTaskInstance>`，用于读取已转入历史表的任务。它不提供修改历史任务的方法。

| 条件组 | 方法 |
|---|---|
| 单条详情 | `detailById`、`detailByOuterId` |
| 人员 | `target`（历史执行人）、`owner`（创建人） |
| 流程关系 | `processInstId`、`processBusinessKey`、`processDefId`、`processDefVerId`、`processGroupId(s)`、`parentTaskInstId` |
| 节点和类型 | `activityDefId`、`activityType`、`taskState`、`scopeId` |
| 完成状态 | `completedTask`、`canceledTask`、`deletedTask`、`terminatedTask`、`compensatedTask`、`erroredTask` |
| 类型 | `userTask`、`userTaskOfWorking`、`userTaskOfNotification`、`nonUserTask`、`eaiTask`、`asyncTask` |
| 时间和耗时 | `beginBefore/After`、`costTimeGreaterThanOrEqual`、`costTimeLessThanOrEqual` |
| 排序 | `orderByBeginTime/EndTime/Priority/Title`，排序条件后接 `asc/desc` |
| 扩展字段 | `ext1` 至 `ext6` 及对应 `Like` 方法 |
| 分类和保密级别 | `IOR/IOBD/IOS/IOC`、`securityLevel`、`lessThanSecurityLevel` |
| 联合查询 | `supportUnion()` 联合活动 WFC 表；`supportPartitionUnion(...)` 查询归档库 |
| 其他 | `listPageNoSort`、`isSupportUnion`、`isSupportPartitionUnion`、`serviceName` |

```java
List<HistoryTaskInstance> history = SDK.getHistoryTaskQueryAPI()
    .processInstId(processInstId)
    .userTaskOfWorking()
    .orderByEndTime()
    .desc()
    .listPage(0, 50);
```

注意：

- `supportUnion()` 会把活动任务表数据并入结果，结果不再是纯历史任务集合。
- `supportPartitionUnion(partitionIndexes, ccId)` 依赖归档库配置和分区索引；当前 JavaDoc 返回实现类 `HistoryTaskQueryAPIImpl`，业务代码不要主动绑定实现类。
- `listPageNoSort` 可避免排序开销，但结果顺序没有业务保证；需要稳定翻页时必须使用明确排序。
- 历史任务应只通过 API 查询，不允许直接更新或删除历史任务表。

[HistoryTaskQueryAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/HistoryTaskQueryAPI.html)

### 5.9 通用查询和操作原则

所有 `BOQueryAPI`、`ProcessQueryAPI`、`TaskQueryAPI`、`HistoryTaskQueryAPI` 都继承通用 `Query`：

1. 先设置业务条件，再执行 `detail/count/list/listPage`。
2. 列表默认分页；只有能证明结果规模很小时才使用无界 `list()`。
3. 排序方法后显式接 `asc()` 或 `desc()`；分页查询必须使用稳定排序，必要时追加唯一 ID 排序。
4. `detail...` 和单条 `get...` 都要处理 `null`，不能假定 ID 一定存在。
5. 查询返回对象不等于已完成权限校验；Controller、ASLP 和后台任务仍需校验调用身份与数据范围。
6. SDK 操作返回影响行数、实例对象或 `ProcessExecuteQuery` 时，应检查结果，不要只依赖“没有异常”。
7. 删除、终止、取消、回退、跳转、收回、批量更新和任务迁移必须具备幂等、授权、审计和失败补偿设计。

### 5.10 运行日志、审计日志与异常

6.3GA 读取已有日志文件使用原生控制台请求：先通过 `CONSOLE_LOG_RT` 发现实际文件名，再用 `CONSOLE_LOG_RT_FILE` 读取。`aws.log` 会随主日志模板及集群实例名变化，不能写死；这与下方写入日志的 SDK 不同。参数、脚本和验收见[日志与定位](../../06-运维排错/日志与定位.md)。

线程和卡死排查另见[线程与卡死定位](../../06-运维排错/线程与卡死定位.md)：`CONSOLE_SLA_JSON_MVCRESOURCE` 的慢任务视图按墙钟执行时长筛选，并非 CPU 或阻塞时间。本机 SDK 已有 `SDK.getManagementAPI().getTrackThread()` 取得当前登记任务；锁关系、死锁与 CPU 增量建议结合标准 `ThreadMXBean`，不能直接序列化携带请求对象的内部模型。

实际项目中确认使用 `SDK.getLogAPI().consoleInfo(...)` 和 `consoleErr(...)` 写平台运行日志。它们适合诊断代码路径、外部调用失败和任务执行结果；`SDK.getAuditAPI()` 面向需要追溯“谁在何时对什么对象做了什么”的审计记录。两者不能互相替代。

日志至少携带可定位但不过度暴露的信息：应用、功能阶段、流程/任务/业务记录 ID、请求或批次号、耗时、结果分类和原异常堆栈。禁止输出密码、Session、Token、私钥、完整请求头、完整附件或大段 BO/接口报文。

异常处理遵守以下规则：

- 不使用 `System.out.println` 或 `printStackTrace()` 代替项目日志；多节点环境下它们难以检索和关联。
- 保留原异常作为 cause，不只记录 `getMessage()` 后丢失堆栈。
- 业务拒绝、输入错误、外部依赖失败和平台内部异常应分类处理。
- 不在 `catch (Exception)` 后无条件返回成功；是否继续抛出由当前扩展点的事务和失败语义决定。
- 全局监听器、定时任务和批处理避免逐条打印成功日志，优先记录批次汇总和少量失败明细。
- 审计日志记录业务动作和操作者，不应保存完整敏感数据；诊断日志也不能当作永久审批记录。

`LogAPI`、`AuditAPI` 的具体方法重载需按目标版本 JavaDoc 核对。本文不把项目中的 `consoleInfo/consoleErr` 用法扩展为未验证的完整日志接口。

## 6. 事件与 SDK 的组合

| 需求 | 优先事件 / API | 说明 |
|---|---|---|
| 保存前校验并阻止保存 | `FORM_BEFORE_SAVE` + `InterruptListener` | `false` 或 `BPMNError` 可阻止后继操作 |
| 任务完成前校验 | `TASK_BEFORE_COMPLETE` + `InterruptListener` | 适用于人工提交和支持该事件的 SDK 流转 |
| 完成后同步外部系统 | `TASK_AFTER_COMPLETE` 或 `PROCESS_AFTER_COMPLETE` + `CCAPI` | 必须设计失败、重试和补偿；After 不代表一定脱离事务 |
| 动态改变后继路线 | `ACTIVITY_ADHOC_BRANCH` + `ValueListener` | 返回节点定义 ID 与参与者，影响范围大 |
| 动态返回参与者 | `ACTIVITY_CONFIRM_PARTICIPANTS` + `ValueListener` | 返回空格分隔的账号，`null` 表示不干预 |
| 统一推送所有新待办 | 全局事件插件 + `ProcessPubicListener` | 通过 `ProcessPublicEventPluginProfile` 注册 |

事件上下文统一从 `ProcessExecutionContext` 获取流程、任务、用户、变量和特定事件参数。详细触发顺序见 [事件监听器.md](./事件监听器.md)。

## 7. 安全与边界

官方 API 架构明确区分本地 SDK 与网络 API：

- Java SDK 在 Server 端本地处理，不需要额外处理网络层签名和 SSL 传输。
- Web / RESTful / SOAP 面向外部调用，必须按协议进行签名、加密、时间戳和凭证保护。
- `access_key`、`secret`、用户名和口令不得写进源码；测试和生产环境使用不同凭证，泄露后立即重置。
- Java SDK 不适用于外部异构系统，也不适用于 Web 层直接开发。
- Web 层需要触发 Server 端操作时，使用平台的 AWS `cmd` 请求框架、CC 发布 Server API 或 ASLP 服务。

## 8. 查询与操作模板

```java
UserContext user = UserContext.fromUID("operator");

ProcessInstance processInst = SDK.getProcessAPI()
    .createProcessInstance("proc_def_id", user.getUID(), "流程标题");

ProcessExecuteQuery startResult = SDK.getProcessAPI().start(processInst);

List<TaskInstance> tasks = SDK.getTaskQueryAPI()
    .processInstId(processInst.getId())
    .target(user.getUID())
    .userTaskOfWorking()
    .listPage(0, 20);

if (!tasks.isEmpty()) {
    ProcessExecuteQuery completeResult = SDK.getTaskAPI()
        .completeTask(tasks.get(0), user);
}
```

上例展示 V7.2.1 已确认的“创建流程实例 → 启动 → 查询待办 → 完成任务”调用关系。生产代码还必须处理 `startResult/completeResult`、空任务、重复提交、权限和异常。

## 官方依据

- [后端 Java API](https://docs.awspaas.com/7#/article/1705774450435489793?bookId=821116598361534464)
- [Java SDK API](https://docs.awspaas.com/7#/article/1663749062863925249?bookId=821116598361534464)
- [API 架构](https://docs.awspaas.com/7#/article/1671350169547091969?bookId=821116598361534464)
- [AWS PaaS Java SDK JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/index.html)

资料核对日期：2026-09-18。七个核心业务接口已按 AWS PaaS V7.2.1 JavaDoc（文档更新日期 2026-07-21）核对；方法和类仍可能随平台版本变化，开发前必须核对部署版本文档。

## 项目约定：创建并启动流程后清回收标记（6.3GA，2026-12-01）

程序创建流程实例并保存关联BO后，启动流程，再对流程及产生的当前人工任务显式执行：

```java
SDK.getProcessAPI().start(instance);
String bindid = instance.getId();
SDK.getProcessAPI().setTrash(bindid, false);
for (TaskInstance task : SDK.getTaskQueryAPI()
        .processInstId(bindid).userTask().activeTask()
        .filterTrash(false).list()) {
    SDK.getTaskAPI().setTrash(task.getId(), false);
}
```

6.3GA实际依赖包已核对`ProcessAPI.setTrash(String, boolean)`、`TaskAPI.setTrash(String, boolean)`存在。`bindid`是流程实例ID，`taskid`是引擎任务实例ID，不能传定义ID或业务BO.ID。示例省略业务前置及任务归属校验，工程应统一封装执行并传递异常。

列举待清标记任务时使用`filterTrash(false)`，以包含可能带回收标记的当前任务；不是让所有业务查询取消回收过滤。不依赖投影对象的isTrash作为调用条件。6.3GA原生TaskInsMapper未填充该属性、对象默认true的问题已实测，参见[节点事件排错约定](../../01-建模/流程/流程事件监听器配置.md)。

这是当前项目的程序创建/启动约定，不声明平台所有版本必须手动清标记。不要直接写WFC_TASK/WFC_PROCESS；不要对已结束流程恢复历史任务。重试复用已有实例，清标记操作可重复，但不能重建业务单据或重新办理起草。流程/任务清标记失败必须暴露，保留现场供重试；参与者、账号、权限和幂等校验仍独立执行。
