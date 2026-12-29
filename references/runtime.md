# Skill、MCP 与 Java 应用如何配合

## 本机环境检查

在 Skill 根目录执行下列命令。`--runtime` 指向已审核的运行包目录，省略时先查 `AWS_BPM_RUNTIME`，7.1GA 再找版本化运行目录，最后查与 Skill 同级的 `aws-bpm-platform-mcp`。离线检查只读文件，不执行目标目录中的程序，不读取口令，不联系平台。

```sh
python3 scripts/check_environment.py --version 7ga --runtime /path/to/aws-bpm-platform-mcp
```

7.1GA 的顶层 status 给出核心环境的下一步。core 核对基础文件，channels 分别列出建模、普通办理、应用管理和诊断入口，optional 分别列出安装向导、账号登记、待办路由、旧版升级和交付示例。各组 PRESENT 仅表示文件齐全。MISSING 时按 missing 的相对路径核对所需文件。缺少示例不影响核心检查，无需因此重装平台。connected 保持 unverified，真实可用范围按当前身份读取 tools/list 核对。完整发行包仍按固定摘要校验，勿修改安装目录内的受管文件。

- `GET_RUNTIME`、`GET_71_KIT` 时，确认是否选对目录。7.1GA 使用[配套公开发行页](https://github.com/waywayxia/aws-bpm-platform-mcp/releases/tag/v0.1.19)中的 macOS 一体包，GitHub 自动生成的源码压缩包没有安装介质。`CHECK_VERSIONS` 先比对两仓契约，不能据此自动降级。`--version 63ga` 只核对 6.3GA 清单，走原 6.3 文档，禁止启动 7 版安装或升级命令。
- `CHECK_UV`、`SYNC_PYTHON` 时在目标环境准备 uv 和 Python 3.11+，进入运行包 `python` 目录执行 `uv sync --locked`。依赖安装需要正常的包源或本地缓存。
- `RUN_DOCTOR` 时从运行包根目录执行 `python/.venv/bin/python -E -s python/examples/doctor_7.py`。`FILES_ONLY` 仅表明安装介质和实例目录匹配。核对实例及授权后，追加 `--live`，使用已登记的本实例钥匙串核对管理员环境、发布清单和只读 stdio。`READY` 仅确认独立进程，仍须核对宿主连接的 `tools/list`。
- `INSTALL_AVAILABLE` 时使用运行包内的首次安装向导。`CHECK_KEYCHAIN` 由用户在本人终端登记，不能借用其他实例凭据。`CHECK_RELEASE_HISTORY` 先核对历史记录，确认首次发布后才可继续初始化。`UPGRADE_AVAILABLE` 在用户已授权的升级范围内按下文执行。`CHECK_UPGRADE_SNAPSHOT` 或其他 `CHECK_*` 先核实原因，禁止重复提交或全量覆盖。

## 自动准备运行包

只有在用户要求准备或使用本机 7.1GA 运行环境且缺包时，才执行[准备脚本](../scripts/prepare_runtime.py)。需要 Python 3.11+ 和 uv。默认下载使用已登录的 gh，浏览器匿名下载后可传 --archive 指定本地 ZIP。仅支持 macOS。使用现有安装先比对版本，不改写开发仓库和自定义配置。

```sh
python3 scripts/prepare_runtime.py
python3 scripts/check_environment.py --version 7ga
```

按固定标签 v0.1.19 下载一体包，核对内置 SHA-256、目录和 50 项清单，保存在 `~/.local/share/aws-bpm-platform/v0.1.19/aws-bpm-platform-mcp`，然后执行 `uv sync --locked`。如果已有发行 ZIP，传 `--archive <文件>` 可跳过 GitHub 下载。`--dest` 指定独立目录，之后检查命令须配套 `--runtime`。`LOCAL_CHANGES` 时保留原目录，改用另一个空目录。摘要不符时停止，不更新预期值迁就未知介质。运行包准备完成不表示已登录、已部署或已添加宿主配置。

## 选择实例身份

进入运行包目录，读 `docs/channels-7.md` 以及 `config/stdio.example.toml`。先运行 `python/.venv/bin/python -E -s python/examples/check_instance_7.py --modeling` 只读检查。正式建模使用独立 `instance_7.py --modeling` 进程，复用该实例已登记的管理身份。14 项建模工具不含应用管理、组织、任务办理或授权，执行写入前核对目标与业务范围。

普通账号由用户在 `7平台业务账号.command` 中本人交互登记。检查使用 `check_instance_7.py --business <别名>`，正式连接使用 `instance_7.py --business <别名>`。多个办理人各用单独的宿主连接和进程，先查本人待办再操作，不在任务参数中切换用户。缺少登记时不得猜口令、借用管理员或覆盖平台引导。当前机器上能启动通道与当前宿主已经配置工具是两项不同检查。

## 按本人待办选择连接

7.1GA macOS 本机运行包 v0.1.19 支持 `7平台双人登记.command`。单人入口 `7平台业务账号.command` 可补充更多普通账号。账号口令只由用户在本人终端登记。用 `doctor_7.py` 取得实例标识，在 `~/.local/share/aws-bpm-platform/roles-7.json` 按运行包的 `config/roles-7.example.json` 配置业务角色、预期 UID 和别名。流程定义及节点 ID 来自实际 `describe_process`。文件仅本人可读写，不保存口令、SID 或其他认证数据。模型版本变更时重新核对。

在运行目录执行 `python/.venv/bin/python -E -s python/examples/route_7.py --flow <业务名>`，另选 `--inventory` 检查登记项、`--start` 检查发起身份，或 `--instance <流程实例ID>` 对照本人待办和活动任务。路由程序只读，不办理。`MATCHED` 返回连接名和任务 ID，使用该身份再次核对 UID、待办与节点后按授权操作。每次流转后重新匹配。`ENDED` 要另查是否正常办结及正式意见。遇到 `MULTIPLE_TASKS` 列出并行候选，不能选第一位代表所有人。`CLAIM_REVIEW` 另核对认领；`ENROLL_REQUIRED` 提示缺少的登记项。用户不符、版本不符、等待、空待办或状态变化均暂停写入，不能回退到管理身份。

## 先判断可用层级

| 现场 | 能交付 | 验收条件 |
|---|---|---|
| 只有本 Skill | 设计、参数草案、差距分析、Java 实现和回退建议 | 明确写出尚未连接、未修改的对象 |
| 已配置 MCP | 依据实际工具、授权与 Schema 读取或操作模型 | 先核对 `aws_gateway_status`、`tools/list`，以角色实际可见的工具为准 |
| 有 Java 工程 | 修订事件、业务服务、控制器或 Handler，并构建测试 | 核对权威工程、JDK、依赖和 Gradle sourceSets |
| 已部署应用 | 执行得到授权的验收场景 | 读取原生页面、审批意见、待办、业务记录或应用状态。构建成功不能代替验收 |

调用路径为 Agent → 宿主已配置的 MCP → Python `aws-dynamic-mcp` → 平台 `com.awspaas.user.apps.tools.mcpserver` → Java Handler → SDK、业务应用或原生命令。安装 Skill 不会安装服务、授予管理员权限、登录平台或上传 JAR。浏览器办理、MCP 调用和 SDK 直调的事件边界可能不同。

## 版本和路由

| 核对点 | 6.3GA | 7.1GA |
|---|---|---|
| 参考目录 | [6.3 适配](63ga/mcp/6.3GA差异与适配.md) | [7 适配](7ga/mcp/7平台差异与适配.md) |
| 常见基址 | `http://127.0.0.1:8088/portal` | `http://127.0.0.1:8088` |
| 默认相对 CMD | `/r/jd`，最终路径只含一个 `/portal` | `/r/jd`，不拼接 6.3 上下文 |
| Java | JDK 8，项目变量 `AWS63_PROJECT` 指向实际源码 | JDK 17，`AWS7_PROJECT` 指向 `通用脚手架/aws7` 或部署方指定工程 |
| 参考工具清单 | [34 项](63ga/tools.json)，本机实时读取 | [50 项](7ga/tools.json)，构建 3 已发布 44 项，构建 4 增加 6 项 |
| 网格字典 | `form.grid_dictionary.configure`，必填含 `fieldName` | `form.configure.grid_dictionary`，当前必填清单不含 `fieldName` |
| 新建流程草稿 | `processDefId` | 还需 `expectedMaxVersionNo`，先读版本清单 |

以上为特定环境的契约快照，条数与版本名都不能识别平台补丁。先核对用户指定版本及目标平台，再查看网关。入口反常时停止登录和写入，不能在另一端口或版本重试凭据。JSON 索引按 MCP `toolName` 查 `action`、`required`、`readOnly`，只列顶层必填项。宿主调用实际列出的工具名，网关负责转为 Java `actionCode` 和工具版本。不能按点号替换规则猜名字。两版网格字典都叫 `form_configure_grid_dictionary`。

## 现场预检与最小闭环

1. 用 `aws_gateway_status({})` 看 `connected`、`capabilityVersion`、`toolCount`。`toolCount` 不含状态工具。若不可用，先确认所选 MCP 进程是否在线。不要整段输出错误正文。
2. 按当前连接列出工具。工具少时先核对通道、身份和发布清单，再检查 Java Handler 是否注册、模型是否同步。普通办理通道看不到应用管理是正常限制。禁止改用其他身份绕过拒绝。
3. **分析存量模型**。`model_list` 限定 `appId`、`modelType`，取得真实 ID 后 `model_discover`。流程说明用 `describe_process`，表单用 `describe_form`，查字段影响用 `model_impact`。同名多版本先查 `list_process_versions`。
4. **变更模型**。确认有写权限及范围后再 `model_plan` → `model_validate` → `model_apply` → 重新 `model_discover`。计划和校验也可能产生记录。保留 `planId`，只向当前计划提交确需的确认值。遇到 `PARTIAL`、超时、基线过期时先回读。默认设计态，发布另行授权。
5. **业务验证**。`check_start_permission` → `start_process_instance` → `list_my_tasks` → `complete_task` → `get_process_status`。正式意见和任务变化一起验收。总分总按[6.3 方案](63ga/mcp/6.3GA总分总预算与中断信号.md)或[7 方案](7ga/mcp/7平台总分总业务案例.md)处理。原生页面 CMD 监听必须通过真实页面复验。
6. **Java 扩展**。优先在设计器可见的节点或流程注册，按 [包约定](shared/03-扩展开发/后端/代码组织与命名约定.md)维护 `event/controller/job/atform` 与根包 `Plugins`。检查 JAR、备份和目标应用，按[部署专题](shared/03-扩展开发/后端/Gradle脚手架与热部署.md)构建。仅授权部署时上传、重载并回读 `app_get`。`app_distribute` 会增加构建号。新工具还需 Handler、注册、Schema、服务端权限、同步定义和重新发现。
7. **7 事务增强**。`diagnostic_txguard_rules` 看生效与草稿，`diagnostic_txguard_errors` 看异常历史，`diagnostic_transaction_snapshot` 看当前 JVM。前两者依赖 `com.awspaas.user.apps.txguard7`，活动快照依赖单独部署的观测 Agent。规则发布和回退由管理员页面完成。详见[日志与线程](7ga/mcp/7平台日志与线程定位.md)和[事务边界](shared/03-扩展开发/后端/事务与异常.md)。

### 按任务检查工具声明

[check_tools.py](../scripts/check_tools.py) 从标准输入读取脱敏的 tools/list JSON，保留工具名、inputSchema、outputSchema 和 annotations，去掉宿主添加的前缀。合并所有分页后再检查。示例命令在 Skill 根目录运行。

    python3 scripts/check_tools.py --version 7ga --task modeling-7 < tools-list.json

| 范围 | --task |
|---|---|
| 建模 | model-read、model-change、grid、modeling-63、modeling-7 |
| 办理 | flow、collaboration、runtime（7.1GA 表单与台账） |
| 管理 | app、app-lifecycle、listener、organization、grant |
| 诊断 | logs、diagnostics、guard |
| 完整发布清单 | all（6.3GA 34 项，7.1GA 50 项） |

all 适合完整清单。单一通道按任务检查，无需扩大权限。CONTRACT_MATCH 表示当前任务的输入输出声明和四项操作注解匹配。对象键顺序忽略，数组顺序保留。REVIEW 查看 differences、unverified 与 extra，声明丢失或结构变化时先核实。INCOMPLETE 表示分页未完成，MISSING 为缺工具，UNSUPPORTED 为版本不支持，DISCONNECTED 为连接明确断开。仅凭文件无法确认登录状态。7.1GA 的六个 runtime 工具仅声明对象型输出，具体字段需另做业务回读。

[环境检查](../scripts/check_environment.py)中 schemas=MATCH 表示本地契约文件与当前 Skill 一致，MISMATCH 需核对所选版本，旧包缺少声明文件会标记 UNVERIFIED。


## 7.1GA 构建 4 业务工具

先按 `tools/list` 核对可用性。仅在业务身份下对本人活动任务调用 `form_runtime_get`，从中取得字段权限、主表 `revision` 和子表 BO 名。`form_runtime_save` 带主表版本和可编辑字段 `values`，保存后复读。`form_grid_list` 返回行版本和编辑、移除权限。`form_grid_save` 每次保存一行，新增不带行号，修改须同时传 `rowId` 和行 `revision`。`form_grid_remove` 仅在明确授权时携带行标识、版本及 `confirm=REMOVE_ROW`。翻页写入沿用读到该行时的 `page` 和 `pageSize`。保存未确认时只读核验，避免重复新增。提交任务和正式意见另用 `complete_task`。

`dw_query` 传 `dwViewId`，只读取当前身份可见数据。新建普通视图和流程视图都走新版 `CONSOLE_M_DW_DESIGNER_CONFIG_OPEN`，流程保留原组和 `dwType=0`，独立表单视图保留实体定义和 `dwType=1`。不使用旧 JQuery 设计页面。本机 7.1GA 升级后六项均通过业务 stdio 验证。

已获授权的 Agent 可在配套 MCP 源码仓运行 `python/.venv/bin/python -E -s python/examples/upgrade_7.py` 预检，带 `--apply` 时自动完成本机 1.0.3 到 1.0.4 升级与六项增量同步。再次预检后可从 1.0.4 升至 1.0.5，保持原 50 项定义，不重新初始化。构建 5 的首装和升级尚待独立实例验证。只支持已登记本机实例、受控安装包和已知发布基线。发现工具额外变动或写入结果不明时先回读，禁止自动重放。

## 新建独立业务应用

MCP v0.1.19 的 macOS 一体包提供 `python/examples/delivery_7.py` 和 `docs/delivery-7.md`，使用平台 7.1GA 应用 1.0.5，无需增加 Java MCP 工具。先看当前实例和已有应用。`inspect --app <应用ID>` 只核对模型数量，`groups --category 用户` 查询开发小组与安全组，组名必须唯一。清单不等于授权。只对获授权的新建测试应用操作，不接管或覆盖存量应用。

从运行包根目录用 `python/.venv/bin/python -E -s python/examples/delivery_7.py` 加动作。`init` 生成独立 Gradle 工程、事件源码、`delivery.json` 和 `verify.py`。调整清单后依次运行 `create`、`models`、`build`、`deploy`、`grant`、`exercise` 和 `verify`。所有平台写入动作须指定 `--app` 和 `--apply`，按本次授权核对安全组和身份。`grant` 对组内成员生效。`build` 依赖目标实例 SDK、JDK 17 与本机 Gradle。不能执行未经审查的 Gradle 工程。

用 `templates` 离线列举模板。单表默认 `simple`。有多条费用、采购项目或合同明细时，用 `init --template master-detail --name <业务名>` 生成主子表和两个节点上的金额校验。按运行包 `docs/delivery-7.md` 配置 `acceptance.lines` 的 `ITEM_NAME` 和 `COST`，自动验收 1 至 20 行，正数金额合计须与 `amount` 一致。申报先保存主表，再在空网格验证临时行增改删、旧版本拒绝和正式行回读。复核核对主子表只读。办结后只验证节点记录的明细行数与合计、回执、意见和台账。总分总等待仍用中断信号。

采购金额分级审批用 `init --template amount-tiers --name 采购分级审批 --limits 5000 50000`。两个可选门槛为递增的正整数元。申报保存主表和明细，再由排他网关按主表 `AMOUNT` 判断。不超过下限走部门审批，超过上限依次走部门、财务、总经理，唯一默认线走部门和财务。`exercise --apply` 默认真实发起四张边界单，核对两个临界值及各自加一分钱的路径。`verify` 按两位办理人的历史任务顺序和任务 ID 核对意见、四行台账及合计。同一 `reviewer` 依次测试所有审批节点，不能据此断言三岗位权限隔离通过。使用 v0.1.19 一体包，旧包先用 `templates` 确认支持该模板。

采购动态互审用 `init --template dynamic-purchase --name 采购动态派单`，再用 `create --claim-role <已核实的测试角色ID> --apply`。两个已登记普通账号都要有启动权且属于同一测试角色，角色成员可见共享待办。按每单 `starter` 轮换发起。节点事件校验变量 `DELIVERY_PICK` 后写入单选人员字段 `APPROVER`，由 `formUser` 派给另一人。财务节点使用 `claimRole`，核对两名候选人看到同一任务 ID、角色及节点，指定审核人认领后再核对归属、提交意见。角色 ID 不等于启动安全组 ID。模板不涉及主管路由、部门层级或三岗隔离。见运行包 `docs/delivery-7.md`。

主管路由先区分组织试验与实际派单。`init --template department-leader --name 主管规则复核` 默认是测试工程。只有用户允许新增测试组织时，才在 `create` 后执行 `hierarchy --apply` 并带上准确应用 ID。创建一个独立公司、一个角色、四部门及五账号。`exercise` 由两位已登记人员办理规则复核单，调用真实主管解析器核对八组输入。`nativeTaskVerified=false`，不能声称测试主管已经签批。原生规则可能选到申请人本人。

实际主管审批初始化时加 `--leader-policy local`、`parent` 或 `nearest`，分别只查本部门、只查直属上级部门、从本部门逐级上找。跳过 `hierarchy`。仅按主部门和在用主管计算，剔除本人，多候选或没有合适人员时停止。节点事件写入 `APPROVER`，平台按 `formUser` 派单。办理前核对申请人及真实主管登记，不能以管理账号代办。该模式已编译和离线测试，尚未实测完整签批。详见运行包 `docs/delivery-7.md`。

合同并行审查与会签用 `init --template contract-review --name 合同联审`。三个独立节点按并行网关汇聚，之后双人全员并签。核对票决节点按正式菜单计票，两票同意进入任选一人归档，否则登记修订。`completionCondition=0.5` 只用于两个归档任务的完成率。`exercise --apply` 会真实办理两单。显式指定 `--participant` 会先给同公司的第三个普通测试账号新增并签待办，再移除未办任务。增减人记录不能计票，不能用普通加签动作代替。模板固定两人会签，未验证三个独立部门分权和重审。见运行包 `docs/delivery-7.md`，只用严格 `verify` 复验。

总分总用 `init --template annual-budget --name 年度预算归集`。配置 `acceptance.scopes` 的 1 至 8 个唯一编码、部门名、编制人别名及金额，另一人复核。`draft` 会触发原来的子单退回重编。`grant` 授权总、子两条流程。下发后由实例级中断信号等待，子单正常结束事件按责任清单重算，齐套才向父实例定向发信号，不在总流程确认前用 `TASK_BEFORE_COMPLETE` 检查齐套。`exercise` 通过管理只读诊断核对等待订阅，普通账号实际办理。`verify` 只读核对本地阶段证据与线上终态及双台账。失去订阅、回调超时或结果不明时先核实父子关联与日志，不重发或广播。单 JVM 内存队列未提供持久补偿。详见运行包 `docs/delivery-7.md`。

持久归集模板用 `init --template annual-budget-durable --name 可恢复年度预算`。先核对该工程已部署 `BudgetStatus`，以独立 stdio 入口 `python/.venv/bin/python -E -s python/examples/budget_status_7.py --project <持久预算工程> --stdio` 接入。只读工具 `budget_rollup_status` 接受 `parentId`、`idempotencyKey` 或 `state`，组合取交集，默认 20 条，最多 50 条。仅使用核实过的本机管理员登记项。普通流程办理身份不提供这项查询。平台 MCP 的 50 项工具不变。

同一只读服务提供 `budget_rollup_scan`。CLI 将 `--stdio` 换成 `--scan --rounds 3 --interval 60` 可连续巡检三轮，后续轮次仅列新增和变化项。每种状态最多读取最近 50 条。PARTIAL 表示截断，按已知父实例补查。没有归集记录的计划无法发现。正常等子单不告警，疑似漏归集默认隔 5 秒复查。RECHECK 要重新查询现场，MANUAL_REVIEW 要人工核实关联和异常。PREVIEW_ONE 仅建议单计划预览，禁止从巡检结果自动提交补偿。

`stateWrites` 包括 DONE 等状态更新，不能视为失败重试次数。`WAITING_FOR_CHILDREN` 先核对在途子单。`CHECK_CHILDREN`、`CHECK_PARENT`、`CHECK_FAILURE` 先按父实例复查归集计数、订阅和日志。`ROLLUP_DONE` 仍须看 `ended` 确认父单终态。没有记录不表示已完成。禁止因查询结果自动补偿、广播或修改状态。详见运行包 `docs/delivery-7.md`。

7.1GA 持久预算受控补偿先核查原状态。独立入口 python/examples/budget_repair_7.py --project <已升级工程> --stdio 默认只开放 budget_repair_preview。显式获准后用 --enable-apply 开放 budget_repair_apply，按五分钟内的 parentId、waitId、previewId 及 confirm=REPAIR_ONE 执行。核对待启动范围、重算金额与定向信号。异常终止、父单结束或预览变化均停止。结果未明先查状态，不自动重试。见运行包 docs/delivery-7.md 单计划受控补偿。

`MODEL_DRIFT` 时停止部署与办理，保留原基线。只有流程摘要差异时可用 `verify-record` 只读核对已办结单据。`RECORD_ONLY` 必须同时报告模型状态，不能当作严格验收通过。

业务键会跨应用冲突，保留自动生成的应用短标识或提供唯一单号。`INSTANCE_CREATE_FAILED` 先查 `AWS_WFC_PROCESS_UN1`、原单和待办，结果未明时禁止换号重发。

先回读模型实际 ID、BO 全名、局部事件挂载和同组视图。整组建完后再定摘要基线。`exercise` 按清单办理测试单，`verify` 只读核对，遇 `pending` 先 `audit`，不要清空记录后重新提交。复杂项目需单独设计业务事件和断言。总分总等待时，若引擎活动数非零但可见任务与各身份待办为空，稳定复查后为 `WAITING`；需要诊断权限才能进一步确认订阅类型，不自动提交或发信号。

## 可配置总分总

7.1GA 单节点采购需求、工时或经费按一个数值求和时，用运行包 docs/purchase-plan.json 为样例，参考 docs/delivery-7.md。新工程在 delivery_7.py init 传入 --template plan-rollup --plan docs/purchase-plan.json。配置 number、year、scopes，每个范围指定 code、name、owner 和 lines，每行填 item、value，可选 draft 演练退回。两个普通账号别名按范围交叉复核，先确认测试组可启动父子流程。总计划按实例等待中断信号。用 verify 核实进度、意见、两张台账和归集记录。沿用预算巡检与补偿通道。多指标、跨节点或多人动态选人尚未覆盖。

### 责任子表动态派单

7.1GA 新工程用 --template plan-roster --plan docs/purchase-plan.json。验收单号自动追加应用摘要。下发时按保存的 1 至 8 行责任清单派单。先新增范围编码和名称，再在主表选择部门、负责人、复核人，输入已有编码后移出焦点，核对责任行。服务端要求同公司有效普通用户、责任部门与负责人主部门一致、禁止自审。实际办理以责任行账号为准。自动验收直接写子表普通列，部门为空时按负责人主部门校验。尚未实测页面选人或第三人复核。详见运行包 docs/delivery-7.md。

## 7.1GA 存量模型修改

MCP v0.1.19 配套 Java 1.0.5。先核对服务端构建，工具数量无法区分构建 4 和 5。具体命令见运行包 docs/delivery-7.md。

- 流程摘要会忽略顶层 uuid 和对象键顺序，保留数组顺序、嵌套 ID 和编码文本。升级后重建旧计划。用 python/examples/process_drift_7.py 比对同实例同版本的历史定义，缺少历史内容时不要覆盖基线。
- 更新表单前核对关联 BO。出现 FORM_BO_FIELD_MISSING 时先扩展 BO，再重新规划表单。只改子表设置时省略 fields，保存后回读列、组件和顺序。FORM_GRID_EMPTY_RULE_ARRAY 提示检查旧子表 ruleControl，勿批量改写。
- 修改实体 BO 字段先查 model.impact 和计划的 impact.relatedModels。关联检查限同应用表单、流程和数据视图，不保证覆盖跨应用引用和动态 SQL。保存后若出现 PARTIAL，先回读目标与关联模型，禁止自动重试或推定已回滚。
- 网格字典按列区分物理字段与输出别名。SQL_SOURCE_PARTIAL 要人工复核。按 coverage.unresolvedByFormScope 排查 direct、indirect、reviewOnly、unmatched，保留全部未解析提示，不能因为 unmatched 就放宽写入检查。
