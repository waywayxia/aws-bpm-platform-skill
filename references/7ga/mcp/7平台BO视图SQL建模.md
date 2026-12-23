# 7平台 BO视图SQL建模

2026-12-10已在本机7平台完成实现、部署与真实验证。本文的“视图”是 `modelType=BO、entityType=VIEW` 的数据库视图，SQL决定字段；页面台账和流程视图使用 `modelType=DW`，见[7平台台账与数据视图](./7平台台账与数据视图.md)。6.3GA对应契约见[6.3GA BO视图SQL建模](./6.3GA%20BO视图SQL建模.md)。

本轮使用 `${AWS7_HOME}`、Java17、MySQL，原生BO设计器依赖标记为7.1.GA，入口为 `http://localhost:8088/r/jd`。这是本机7的验收结果，不代表所有7.x补丁、数据库或远程环境已通过。远程7.2.1环境尚未部署本次制品。

## 最小调用与默认值

复用 `model.plan → model.validate → model.apply → model.discover`，客户端显示的工具名分别为 `model_plan/model_validate/model_apply/model_discover`。没有新增工具名，当前本机发布集仍为29项。

新建视图：

```json
{
  "modelType": "BO",
  "modelId": "VIEW_EU_MCP_LEDGER",
  "operation": "CREATE",
  "desiredContent": {
    "appId": "com.awspaas.user.apps.tools.mcpserver",
    "name": "VIEW_EU_MCP_LEDGER",
    "categoryName": "测试建模",
    "entityType": "VIEW",
    "viewSql": "SELECT ID,ORGID,BINDID,CREATEDATE,CREATEUSER,UPDATEDATE,UPDATEUSER,PROCESSDEFID,ISEND,DOC_TITLE,CATEGORY,AMOUNT FROM BO_EU_STAGE5_LEDGER"
  }
}
```

示例来源BO为本机历史验收资产；换环境先discover实际来源，不能假定示例表已存在。`modelId`是新建计划标识，建议与完整视图名相同；apply返回平台生成的真实UUID，后续优先使用该UUID，也可通过完整实体名discover。

| 参数 | 约定 |
|---|---|
| appId | 已安装的目标应用；apply继续检查现有应用白名单，原生设计器检查调用方权限 |
| name | 完整 `VIEW_<应用tablePrefix>_<后缀>` 名称，CREATE总长度不超过30字符；例中应用前缀为EU |
| categoryName | CREATE必填，UPDATE可沿用原分类 |
| title | 可省略或为空，默认完整实体名 |
| entityType | CREATE显式传VIEW；省略继续沿用TABLE契约 |
| viewSql | 必填SQL，支持单条SELECT、JOIN、子查询、UNION/UNION ALL；结果列定义全部字段 |
| viewType | 默认COMMON，仅支持COMMON |
| target | 默认_local；省略或空值均表示本地；不支持远程数据源 |
| mode | 默认DRAFT；BO没有流程发布态，保存后立即生效 |

VIEW不传 `fields/items/columns/replaceFields`。新增、移除、调整字段应修改SQL的投影列。TABLE沿用既有fields增量保存规则；更新默认保留未提字段，`replaceFields=true`才表示替换。不能把已有TABLE转换为VIEW，也不能反向转换；不支持借更新更换应用、实体名称、数据源或特殊视图类型。

仅更新视图SQL：

```json
{
  "modelType": "BO",
  "modelId": "<已有视图UUID或完整实体名>",
  "operation": "UPDATE",
  "desiredContent": {
    "viewSql": "SELECT ID,ORGID,BINDID,CREATEDATE,CREATEUSER,UPDATEDATE,UPDATEUSER,PROCESSDEFID,ISEND,DOC_TITLE,CATEGORY,AMOUNT FROM BO_EU_STAGE5_LEDGER UNION ALL SELECT ID,ORGID,BINDID,CREATEDATE,CREATEUSER,UPDATEDATE,UPDATEUSER,PROCESSDEFID,ISEND,DOC_TITLE,CATEGORY,AMOUNT FROM BO_EU_STAGE5_LEDGER WHERE 1=0"
  }
}
```

该示例的第二分支为空，仅用于复验UNION字段推导；实际多来源业务须替换为真实来源及筛选条件。可同时传title/categoryName，未传则保留。

validate只需 `{ "planId": "<plan返回值>" }`，7当前工具Schema不接收desiredContent。确认status为VALIDATED后apply：

```json
{"planId":"<plan返回值>","confirmToken":"<仅当计划返回该令牌时传入>"}
```

沿用既有确认令牌、目标校验和、基线和重复应用规则，不新增人工确认步骤。需要DELETE时也使用同一计划链，先处理使用该视图的下游依赖，不直接删数据库对象。

## SQL、字段与并发保护

先以MySQL语法解析、规范化单条查询，拒绝写语句、多语句、INTO、参数/变量、锁定子句，以及SLEEP、BENCHMARK、LOAD_FILE、GET_LOCK、RELEASE_LOCK等明确不适用的函数。当前只验证MySQL方言。

以 `SELECT * FROM (<已检查SQL>) MCP_VIEW_SCHEMA WHERE 1=0` 读取结果元数据，查询超时15秒，不加载全部业务行。输出字段名必须是不重复的标识符；表达式应有AS别名。SQL必须包含平台公共字段：

| 类型 | 字段 |
|---|---|
| 文本 | ID、ORGID、BINDID、CREATEUSER、UPDATEUSER、PROCESSDEFID |
| 日期/时间 | CREATEDATE、UPDATEDATE |
| 数值 | ISEND |

字段名称、类型、长度及顺序由结果元数据推导。plan保存字段形状；validate和apply重新检查，来源结构变化后拒绝旧计划。来源数据内容变化不会自动使建模计划过期。字段元数据校验不等于业务数据约束验收，UNION后的ID仍应保持业务所需的稳定性和唯一性。

CREATE写入前检查同名物理表/视图，不允许使用不同modelId覆盖已有实体。CREATE与UPDATE按应用及完整视图名共用进程内写入锁；占用期间返回PLAN_BUSY，不能盲目并发重试。该锁只覆盖当前JVM，集群并发仍需分布式协调，未在本轮验证。

多张明细汇总到主表时，先把明细UNION成派生表，再与主表JOIN，避免两张子表直接关联导致行数相乘。UNION各分支应明确对齐列名、顺序和类型，尤其不要对不同结构来源直接SELECT *。

SQL更新可能影响表单、报表及其它视图。调用方应检查下游引用并保留需要的列名和类型；本能力不会自动改写数据窗口列、表单或菜单。

## 7原生命令及回读

| 操作 | 本机7命令与参数 |
|---|---|
| 新建 | CONSOLE_M_BO_DESIGN_CREATE；boType=VIEW、viewType=COMMON、target=_local；entityName为去掉VIEW_<应用前缀>_后的后缀，viewSQL按原生约定Base64编码 |
| 更新前检查 | CONSOLE_M_BO_DESIGN_VIEWDATA_SQLSYNTAXCHECK；boDefId、viewType、明文viewSQL |
| 保存SQL | CONSOLE_M_BO_DESIGN_VIEWDATA_SAVE；boDefId、viewType、Base64编码viewSQL |
| 修改标题/分类 | CONSOLE_M_BO_DESIGN_BASEDATA_SAVE；保留原管理员、托管、安全级及集合配置 |
| 设计器回读 | CONSOLE_M_BO_DESIGN_VIEW_OPEN_JSON；boDefId；data可能为JSON字符串，需解析后核对viewSql |

VIEW独立调用原生路径，不进入TABLE的MAPS_SAVE，不以手写XML代替数据库视图创建。discover仅对VIEW额外加入viewType，TABLE快照格式不变。

保存后核对应用、实体名、标题、分类、entityType、viewType、本地数据源、规范化SQL、模型字段数量/顺序/类型，并再次读取物理视图元数据核对完整字段形状。只有一致才返回APPLIED及cacheStatus=VERIFIED。

写入前拒绝返回FAILED、writeAttempted=false、saved=false；未保存的模型条目status为UNKNOWN。开始写入后无法确认结果或回读不符，返回PARTIAL并提供已知真实模型ID及错误；先discover和查日志，不自动删除、恢复SQL或换名重建。重复apply已成功的同一计划不再次写入。

## 构建、发布与权限

权威源码为当前文档项目 `通用脚手架/aws7/com.awspaas.user.apps.tools.mcpserver/src/main/java`。本轮使用JDK17及Gradle离线构建；运行JAR与构建JAR的SHA256一致，仅重载MCP应用。

发布定义通过既有管理员命令 `com.awspaas.user.apps.tools.mcpserver_seed_modeling_tools`，传 `confirm=SEED_BO_VIEW_TOOLS`。该入口仅同步model.plan说明，重新封存发布校验和并刷新能力缓存；真实对比其余28项工具定义未变。客户端刷新capabilities即可获得新说明。VIEW快照新增viewType，部署前尚未应用的旧视图计划应重新plan；TABLE快照格式不变。

本机普通账号lisi拥有生成建模计划的工具授权，但没有原生控制台保存权限。实测UPDATE计划可生成，apply在原生检查处返回403，writeAttempted=false，视图未改。不要把“可以plan”当作“可以落模型”，也不要修改SID引导账号来绕过原生权限。部署和验收使用管理员控制台登录 `CONSOLE_ADMIN_LOGIN`；普通门户登录 `CLIENT_USER_LOGIN` 的admin会话不能替代控制台会话。

备份位于本机 `${BPM_BACKUP_ROOT}/aws7-bo-view-20261210`，含变更前源码、运行JAR及工具定义。不修改6.3GA Java工程。

## 已验证范围与复验

- Java17构建成功；23个独立Java测试入口、共587项断言通过，新增BoViewServiceTest覆盖42项；Python回归42项通过。
- 真实CREATE自动生成11列，省略title时默认实体名；只传viewSql的UNION ALL更新自动增至12列，回读VERIFIED，重复apply不新增视图。
- 真实LEFT JOIN + UNION派生表保存通过；只读数据库核对视图与预期来源的3条数据逐值一致。
- 标题/分类更新与原生设计器SQL回读一致；旧模型基线及来源结构变化均拒绝。
- 10类非法参数/SQL/类型转换被拒绝；同名物理对象冲突在写入前失败，原视图未变。
- 两个不同CREATE计划并发申请同名实体，一个APPLIED、另一个PLAN_BUSY，未覆盖已有对象。
- 独立临时TABLE来源的增量更新保留原字段；普通账号保存被拒绝；既有来源BO模型摘要未变。
- 临时视图及临时来源通过MCP DELETE清理；模型集合恢复到原有69项，数据库元数据确认4个临时实体均已不存在。没有修改既有来源BO数据或流程。

脱敏记录见[7 BO视图验收证据](./examples/7-bo-view-verification-20261210.json)。复验脚本为[verify_7_bo_view.py](./examples/verify_7_bo_view.py)，覆盖CREATE、SQL-only UNION更新、默认值、重复apply、旧基线、非法参数、来源模型摘要及删除。脚本默认清理，传--keep可保留；PARTIAL时保留已知模型等待排查。

```sh
# 在mcp目录执行，交互输入管理员控制台SID；也支持AWS_MCP_SID环境变量。
.venv/bin/python examples/verify_7_bo_view.py \
  --source-bo BO_EU_STAGE5_LEDGER \
  --name VIEW_EU_MCP7_RECHECK \
  --run --output /tmp/7-bo-view-result.json
```

本次未做数据窗口消费、页面视觉验收、其它数据库方言、远程7.2.1部署、集群及大数据量性能测试。这些范围需在实际项目中单独验收。
