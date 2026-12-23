# 运行时实例与 BO 对象

本文供后端扩展读取**已经存在的数据对象**时速查。查询、创建、状态变更的入口仍见 [SDK与API索引](./SDK与API索引.md)；流程、表单、BO 的**模型定义**见 [模型数据访问](./模型数据访问.md)。下列四类对象的方法按 AWS PaaS V7.2.1 JavaDoc（更新于 2026-07-21）提炼；无法从 JavaDoc 确认的行为单独标注。

| 对象 | 表示什么 | 常见获取入口 |
|---|---|---|
| `TaskInstance` | 一条活动任务；`TaskAPI.getTaskInstance(id)` 也可能返回历史任务 | `SDK.getTaskAPI().getTaskInstance(id)`、`TaskQueryAPI` |
| `HistoryTaskInstance` | 转入历史的任务，继承 `TaskInstance` | `SDK.getTaskAPI().getTaskInstanceOfHistory(id)`、`HistoryTaskQueryAPI` |
| `ProcessInstance` | 一条流程运行实例，包括已创建但尚未启动的实例 | `SDK.getProcessAPI().getInstanceById(id)`、`ProcessQueryAPI` |
| `BO` | BO 表中的一条业务记录/待写入记录 | `SDK.getBOAPI().get(boName, boId)`、`BOQueryAPI`、`new BO()` |

这些是**数据对象**，不是负责写入或推动引擎的 API；更改对象属性不等于持久化，也不能直接修改流程/任务控制表。

## 1. TaskInstance：任务实例

6.3GA 跨部门实测中，转办会保留任务 ID 并改变 `target`。代理办理后的 `target` 和意见 `createUser` 仍为原办理人，历史 `delegateUser` 标明代理人。收回加签时也需结合动作和留言判断角色。详见[协办审计](../../02-流程引擎/流转控制.md#转办委托与加减签)。

类型：`com.actionsoft.bpms.bpmn.engine.model.run.delegate.TaskInstance`（接口）。

| 方法 | 用途与边界 |
|---|---|
| `getId()`、`getProcessInstId()` | 任务实例 ID、所属流程实例 ID；不能互换 |
| `getProcessDefId()`、`getProcessDefVerId()`、`getProcessGroupId()` | 所属流程定义、主版本、流程组；不是流程实例 ID |
| `getActivityDefId()`、`getActivityType()` | 节点定义 ID、节点类型；不是任务实例 ID |
| `getTitle()`、`getFormSummary()`、`getTaskInfo()` | 标题、表单摘要、任务信息；不应从标题解析业务 ID |
| `getOwner()` | 创建人账号；EAI 任务可能是外部系统简称，不是执行人 |
| `getTarget()` | 任务执行人账号，人工及 EAI 任务适用；不等于显示姓名，也不能一概视为实际点击完成的人 |
| `getDelegateUser()` | 委托代理执行的代理人账号；未代理时为空串，不能覆盖 `getTarget()` 的含义 |
| `getOwnerDepartmentId()`、`getTargetDepartmentId()`、`getTargetRoleId()`、`getTargetCompanyId()` | 组织信息；非人工任务通常为空串，不宜无条件用于组织查询 |
| `getParentTaskInstId()`、`getDispatchId()` | 父任务与派发关系；首任务的父任务 ID 为空串 |
| `getControlState()`、`getState()` | 控制状态参考 `TaskRuntimeConst`；人工任务的待办、传阅、加签等类型参考 `UserTaskRuntimeConst`。不能只靠字符串猜状态 |
| `getClaimType()`、`getClaimResourceId()` | 公共池认领相关信息；非公共池的资源 ID 为空串 |
| `getPriority()` | 优先级：0 低、1 普通、2 中、3 高 |
| `getBeginTime()`、`getEndTime()`、`getDueTime()`、`getReadTime()` | 创建/结束/到期/阅读时间；未结束的结束时间、未设到期的到期时间、未读或不适用的阅读时间为 `null` |
| `getReadState()` | 阅读状态：0 未读、1 已读；仍需考虑任务类型 |
| `getExt1()`～`getExt6()`、`getExt7()`、`getExt8()` | 扩展值；前六个为 `String`，第七个为 `long`，第八个为 `double` |
| `getIOBD()`、`getIOR()`、`getIOS()`、`getIOC()` | 分类信息；只有启用了对应高级分类管理时才有业务意义 |
| `isHistoryTask()`、`isEAITask()`、`isDraft()`、`isTrash()`、`isAsync()` | 历史、EAI、草稿、回收站、异步标记；`toEAITask()` 只在 EAI 场景使用 |

```java
import com.actionsoft.bpms.bpmn.engine.model.run.delegate.TaskInstance;
import com.actionsoft.sdk.local.SDK;

TaskInstance task = SDK.getTaskAPI().getTaskInstance(taskInstId);
if (task == null) {
    // 活动表和历史表都没有这条任务；由调用方决定返回、记录或报错。
    return;
}
String processInstId = task.getProcessInstId();
String assignedUid = task.getTarget();
boolean ended = task.isHistoryTask();
```

`getTaskInstance(id)` 先查活动任务、再查历史任务，未命中返回 `null`。公共池候选人、委托代理人、创建人和实际操作人是不同概念；例如“获取任务办理者”若指任务上记录的执行账号才使用 `getTarget()`，不要用 `getOwner()` 代替。某些事件上下文可能传入 `taskInst` 但 `getId()` 为空，见 [流程全局事件监听器](./流程全局事件监听器.md)。

## 2. HistoryTaskInstance：历史任务

类型：`com.actionsoft.bpms.bpmn.engine.model.run.delegate.HistoryTaskInstance`，**继承 `TaskInstance`**；因此任务的 ID、`getTarget()`、`getOwner()`、`getDelegateUser()` 等仍可读取。

| 方法 | 用途与边界 |
|---|---|
| `getEndTime()` | 结束时间；未结束时可能为 `null`，不要先对它做时间运算 |
| `getExecuteCostTime()` | 创建到结束的总耗时，单位毫秒 |
| `getExecuteExpireTime()` | 超出 KPI 的耗时，单位毫秒；与总耗时不同 |
| `getEndEngineNode()` | 结束时的引擎节点信息 |
| `isDelegate()` | 是否有委托代理执行标记；具体账号仍看相关字段 |
| `isUndo()` | 与收回相关的标记；只是允许收回的必要条件之一，**不是**完整的收回许可判断 |

```java
import com.actionsoft.bpms.bpmn.engine.model.run.delegate.HistoryTaskInstance;
import com.actionsoft.sdk.local.SDK;

HistoryTaskInstance history = SDK.getTaskAPI()
    .getTaskInstanceOfHistory(taskInstId);
if (history != null) {
    String assignedUid = history.getTarget();
    long costMs = history.getExecuteCostTime();
    // isUndo() 不能单独作为调用 undoTask(...) 的授权依据。
}
```

需要批量查询时使用 `HistoryTaskQueryAPI`。它默认面向历史任务，但启用 `supportUnion()` 后会合并活动表结果，不能再把每条结果都视作已结束。历史记录不可通过修改对象或直接更新历史表改变；引擎操作参照 `TaskAPI`。

## 3. ProcessInstance：流程实例

类型：`com.actionsoft.bpms.bpmn.engine.model.run.delegate.ProcessInstance`（接口）。`ProcessAPI.createProcessInstance(...)` **创建**与 `start(...)` **启动**是两步；读到对象不意味着流程已经启动。

| 方法 | 用途与边界 |
|---|---|
| `getId()`、`getAppId()` | 流程实例 ID、所属应用 ID |
| `getProcessBusinessKey()` | 对接外部系统的业务主键；应保持流程实例全局唯一，不要当作平台生成的实例 ID |
| `getProcessDefId()`、`getProcessDefVerId()`、`getProcessGroupId()` | 流程定义 ID、主版本 ID、组 ID；三者不等同 |
| `getTitle()`、`getRemark()` | 标题、备注；不宜从标题推断外部业务主键 |
| `getCreateUser()`、`getCreateUserOrgId()`、`getCreateUserDeptId()`、`getCreateUserRoleId()` | 创建人及当时组织关联；非人工流程的相关值为空串 |
| `getCreateUserLocation()` | 创建人位置快照，供历史审计，不代表实时组织关系 |
| `getCreateTime()`、`getStartTime()`、`getEndTime()` | 创建、启动、结束时间；未启动/未结束时相应时间为 `null` |
| `getStartTaskInstId()`、`getStartActivityId()`、`getEndActivityId()` | 开始任务/节点和结束节点；未结束时结束节点 ID 为空串 |
| `getParentProcessInstId()`、`getParentTaskInstId()` | 子流程的父实例/父任务；独立或根流程为空串 |
| `getControlState()`、`isStart()`、`isEnd()`、`isException()`、`isOvertime()` | 控制状态及启动、结束、异常、超期标记；状态值参考 `ProcessRuntimeConst` |
| `isSubProcess()`、`isExistSubProcess()`、`isProcess()` | 是否子流程、是否含子流程、是否正常流程；`isProcess()` 为 false 时可能是仅存储控制记录 |
| `getExecuteCostTime()`、`getExecuteExpireTime()` | 执行总耗时、超出 KPI 耗时，单位均为毫秒 |
| `getSecurityLayer()` | 保密级别：0 普通、1 秘密、2 机密；方法名是 `Layer`，不是 `Level` |
| `getExt1()`～`getExt6()`、`getExt7()`、`getExt8()` | 扩展值：前六个 `String`，第七个 `long`，第八个 `double` |
| `getIOBD()`、`getIOR()`、`getIOS()`、`getIOC()` | 分类信息；取决于高级分类管理配置 |
| `getRemindTimes()`、`isTrash()`、`isAsync()`、`getAiAgentInstId()` | 催办次数、回收站/异步标记、AI Agent 实例 ID；非 AI 场景最后一项可能是空串或 `null` |

```java
import com.actionsoft.bpms.bpmn.engine.model.run.delegate.ProcessInstance;
import com.actionsoft.sdk.local.SDK;

ProcessInstance process = SDK.getProcessAPI().getInstanceById(processInstId);
if (process == null) {
    return;
}
String definitionId = process.getProcessDefId();
boolean started = process.isStart();
boolean ended = process.isEnd();
```

`ProcessInstance` 描述某一条运行记录，`ProcessDefinition` 则描述模型。流程变量通过 `ProcessAPI.getVariable(s)` 读取，不应从 `ProcessInstance` 猜测不存在的 getter；推进、挂起、终止和修改标题等仍使用 `ProcessAPI`。

## 4. BO：业务记录

类型：`com.actionsoft.bpms.bo.engine.BO`（类）。它代表 BO 表的一行**业务数据**，内部以 `Map<String, Object>` 保存字段名和值；字段实际类型取决于 BO 模型，不是所有字段都为字符串。`BO` 不等于 `BOModel` 表/字段模型；后者见 [模型数据访问](./模型数据访问.md)。

| 方法 | 返回/作用与注意事项 |
|---|---|
| `new BO()`、`set(field, value)` | 新建对象并按 BO 元数据字段名赋值；`set` 返回当前 `BO`，可链式赋值，不会单独持久化 |
| `get(field)` | 返回字段原始值 `Object`，可能来自手动赋值或 JDBC 查询；需要按字段类型处理 |
| `getString(field)` | 返回字段的 `String` 值；不能假定所有数字、日期值都可按预期自动转换 |
| `get(field, TargetType.class)` | 泛型读取目标类型，例如 `get("AGE", Integer.class)`；转换行为和空值边界按目标环境验证 |
| `containsKey(field)`、`asMap()` | 判断对象内是否有该字段数据；取得 `Map<String, Object>` 全部数据。`containsKey` 不等同于“值非空”；不要假设 `asMap()` 返回的是可安全修改的独立副本 |
| `getId()`、`isNew()` | 记录 ID；`isNew()` 按 ID 是否为空判断对象是不是新数据。**表单保存事件是否创建**应使用 `FORM_EVENT_PARAM_ISCREATE`，不能只用对象 ID 推断事件操作 |
| `getBindId()`、`setBindId(String)` | 读取/设置与 BO 记录关联的流程实例 `BINDID`；不要误当作本条 BO 记录 ID |
| `getProcessDefId()`、`getOrgId()` | 流程定义 ID、所属单位 ID；与流程实例 ID、创建人账号不同 |
| `getCreateUser()`、`getUpdateUser()`、`getCreateDate()`、`getUpdateDate()` | 创建/修改人账号与日期；两个日期返回 `java.util.Date` |
| `isEnd()` | 该 BO 关联的流程实例是否结束；不是这条记录是否已持久化 |
| `getModel()` | 取得该 BO 对应的 `BOModel` 元数据，可进一步查看字段定义；不从模型对象读取业务行 |
| `toJSONObject()` | 将全部数据转为 JSON 对象；序列化后的字段格式仍需按目标版本及字段类型验证 |

`setAll(Map<String, Object>)`、`remove(field)`、`removeAndGet(field)` 也存在；`removeAndGet` 在字段不存在时返回 `null`。对已有记录调用这些方法只改变对象中的数据，不代表数据库已经更新。`setId`、`setCreateUser/Date`、`setUpdateUser/Date` 等元数据 setter 虽然存在，业务代码不要为绕开平台维护规则而随意覆盖。

### BO 记录与流程实例的关联

对于**关联流程实例的 BO 记录**，平台字段 `BINDID` 对应这条流程实例的 ID，即 `ProcessInstance.getId()`；JavaDoc 明确给出 `BO.getBindId()` / `BO.setBindId(String)`。`BOID`（`BO.getId()` 所表示的记录 ID）定位的是**某条 BO 记录**，`BINDID` 定位的是**关联的流程实例**；同一流程实例下的不同 BO 记录不能仅靠 `BINDID` 区分。

查询入口是 `BOQueryAPI.bindId(processInstId)`（筛选记录）和 `detailByBindId(processInstId)`（按流程实例 ID 读取主表记录）；见 [SDK与API索引](./SDK与API索引.md)。不要把纯数据型 BO 记录的关联语义按流程表单记录处理，也不要为建立关联直接改库。

```java
import com.actionsoft.bpms.bo.engine.BO;
import com.actionsoft.sdk.local.SDK;

BO row = SDK.getBOAPI().get(boName, boId);
if (row != null) {
    String amountText = row.getString("AMOUNT");
    String processInstId = row.getBindId(); // 流程关联记录的 BINDID
    // 数值解析、字段不存在、空值和权限按业务模型处理。
}
```

`BOAPI.get` 未命中返回 `null`。表单事件的 `FORM_EVENT_PARAM_FORMDATA` 也可能提供 `BO`，Ajax 子表可能提供 `List<BO>`，但必须区分事件类型、主子表和 `boName`；见 [事件监听器](./事件监听器.md)。`set` 修改内存中的对象后，持久化要调用适用的 `BOAPI.create/update`，不能把 `set` 当作数据库更新；流程关联记录与纯数据型记录的创建入口不同。

`BOAPI.create/createDataBO` 的 JavaDoc 明确说明：创建成功后的 ID 可从传入的 `recordData.getId()` 取得；批量创建则可从传入的各个 `BO` 对象取得 ID。

**仍需目标环境验证**：JavaDoc 未明确一般 `get`/`getString`/泛型 `get` 在字段缺失、类型不符时的全部返回或转换细节，以及 `asMap()` 是否为独立副本。不要把 `BO.isNew()` 当作表单保存事件的“新建”标记。

## 5. 审批意见与节点意见配置

审批意见至少涉及三类容易混淆的对象：

| 类型 | 所在层次 | 含义 |
|---|---|---|
| `TaskCommentModel` | 运行数据 | 已提交到流程历史中的任务审批意见 |
| `TaskCommentTempModel` | 运行数据 | 当前任务暂存但尚未正式提交的意见 |
| `CommentModel` | 模型定义 | 人工任务节点配置的意见动作/选项，不是某次实际审批记录 |

正式意见可按流程实例 ID 读取：

```java
import com.actionsoft.bpms.bpmn.engine.model.run.TaskCommentModel;
import com.actionsoft.sdk.local.SDK;

List<TaskCommentModel> comments =
    SDK.getProcessAPI().getCommentsById(processInstId);

for (TaskCommentModel comment : comments) {
    String taskInstId = comment.getTaskInstId();
    String activityName = comment.getActivityName();
    String actionName = comment.getActionName();
    String message = comment.getMsg();
    String createUser = comment.getCreateUser();
    Date createDate = comment.getCreateDate();
}
```

意见与任务通过 `taskInstId` 关联。按流程读取后若只需要某个任务的意见，应显式过滤；列表为空或没有匹配项都是正常边界，不要直接对查找结果调用 getter。排序需求应使用 `createDate` 并为时间相同的记录设计稳定次序，不能依赖 API 返回的偶然顺序。

写入入口在 `TaskAPI`：

- `setComment(...)`：保存暂存意见；
- `getCommentOfTemp(...)`：读取任务暂存意见；
- `commitComment(...)`：正式提交意见并形成历史记录。

具体重载参数随版本核对，不要根据项目业务代码猜签名。提交意见会改变运行数据，不要直接更新意见物理表，也不要通过修改 `TaskCommentModel` 对象期待自动持久化。

`CommentModel` 来自人工任务模型，例如 `UserTaskModel.getCommentModels()`；其中动作名、默认项等描述的是节点配置。它可以帮助渲染或解释可选动作，但不能证明某个办理人实际执行过该动作。

### 意见读取边界

- `actionName`、节点名称和显示文本可能被管理员修改或国际化，不应作为跨系统稳定代码；需要稳定协议时另存业务代码。
- `createUser` 是账号标识，显示姓名需通过组织 API/Cache 解析，并处理用户已删除或停用。
- 暂存意见与正式历史意见不能合并为同一种状态；只有正式提交后才能作为审批历史。
- 审批意见可能包含个人信息或业务敏感内容，不应完整写入普通日志。
- 流程任务状态、实际办理人和意见分别核对；有意见不等于任务已完成，无意见也不等于未办理。

## 来源与校验

- [TaskInstance JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bpmn/engine/model/run/delegate/TaskInstance.html)
- [HistoryTaskInstance JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bpmn/engine/model/run/delegate/HistoryTaskInstance.html)
- [ProcessInstance JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bpmn/engine/model/run/delegate/ProcessInstance.html)
- [BO JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/bo/engine/BO.html)（方法签名已核对；部分运行时语义仍需验证）
- [AWS PaaS Java SDK JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/index.html)（`TaskCommentModel`、`TaskCommentTempModel`、`CommentModel` 及意见 API）

以上为高频字段速查，不代替目标版本 JavaDoc、实际模型配置及运行时验证。
