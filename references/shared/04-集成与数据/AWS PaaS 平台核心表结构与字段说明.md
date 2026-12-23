# AWS PaaS 平台核心表结构与字段说明

> 来源：`数据库表结构参考.pdf`，PDF 71 页，文件元数据创建时间为 2017 年 5 月。
> **该原件不在本仓库中**，本站为逐表文本转写；需要核对原始分页、跨行单元格或索引名时，应向文档维护方索取 PDF。
> 虽然来源 PDF 较早，已有核心字段的名称和说明仍可作为新版平台的参考；新版可能增加扩展属性字段。
> 本文不是可直接执行的建表脚本。实际迁移前仍须核对 A、B 环境的字段、类型及约束，确认新增字段的处理方式。
> PDF 的跨行单元格、索引名和分页可能在文本提取后分为两行；遇到疑义请核对所标 PDF 页。

## 表目录

| 序号 | 表名 | 参考页 |
|---:|---|---:|
| 1 | [WFC_PROCESS](#table-wfc_process) | 3 |
| 2 | [WFC_TASK](#table-wfc_task) | 5 |
| 3 | [WFC_TRANSITION](#table-wfc_transition) | 7 |
| 4 | [WFC_VAR](#table-wfc_var) | 7 |
| 5 | [WFC_TASKMID](#table-wfc_taskmid) | 8 |
| 6 | [WFC_COMMENTTEMP](#table-wfc_commenttemp) | 9 |
| 7 | [WFC_COMMENT](#table-wfc_comment) | 10 |
| 8 | [WFC_FORMFILES](#table-wfc_formfiles) | 10 |
| 9 | [WFC_URLTOKEN](#table-wfc_urltoken) | 11 |
| 10 | [WFH_TASK](#table-wfh_task) | 12 |
| 11 | [WFH_RISKEVENT](#table-wfh_riskevent) | 14 |
| 12 | [WFH_TRANSITION](#table-wfh_transition) | 14 |
| 13 | [WFH_VAR](#table-wfh_var) | 15 |
| 14 | [WFH_COMMENT](#table-wfh_comment) | 15 |
| 15 | [WFH_FORMSNAPSHOT](#table-wfh_formsnapshot) | 16 |
| 16 | [WFH_FORMPRINT](#table-wfh_formprint) | 17 |
| 17 | [WFH_URLTOKEN](#table-wfh_urltoken) | 17 |
| 18 | [SYSFLOWURGE](#table-sysflowurge) | 18 |
| 19 | [ORGCOMPANY](#table-orgcompany) | 19 |
| 20 | [ORGDEPARTMENT](#table-orgdepartment) | 19 |
| 21 | [ORGROLE](#table-orgrole) | 20 |
| 22 | [ORGTEAM](#table-orgteam) | 21 |
| 23 | [ORGTEAM_MEMBER](#table-orgteam_member) | 21 |
| 24 | [ORGUSER](#table-orguser) | 22 |
| 25 | [ORGUSERMAP](#table-orgusermap) | 23 |
| 26 | [VORGUNIT](#table-vorgunit) | 24 |
| 27 | [VORGDEPT](#table-vorgdept) | 25 |
| 28 | [VORGUSER](#table-vorguser) | 25 |
| 29 | [SYS_AC](#table-sys_ac) | 26 |
| 30 | [SYS_PERMISSION](#table-sys_permission) | 27 |
| 31 | [SYS_PERMISSIONLIST](#table-sys_permissionlist) | 27 |
| 32 | [SYS_PERMISSIONASSN](#table-sys_permissionassn) | 28 |
| 33 | [SYS_DELEGATION](#table-sys_delegation) | 28 |
| 34 | [SYS_DELEGATIONSCOPE](#table-sys_delegationscope) | 29 |
| 35 | [SYS_NAV_SYSTEM](#table-sys_nav_system) | 30 |
| 36 | [SYS_NAV_DIRECTORY](#table-sys_nav_directory) | 31 |
| 37 | [SYS_NAV_FUNCTION](#table-sys_nav_function) | 31 |
| 38 | [SYS_PORTLET](#table-sys_portlet) | 32 |
| 39 | [SYS_USERPORTAL](#table-sys_userportal) | 33 |
| 40 | [SYS_IOX](#table-sys_iox) | 34 |
| 41 | [SYS_USERPROFILE](#table-sys_userprofile) | 34 |
| 42 | [SYS_FUNCTION_ACCESS](#table-sys_function_access) | 35 |
| 43 | [SYS_SEQUENCE](#table-sys_sequence) | 35 |
| 44 | [SYS_DW_USER_PROFILE](#table-sys_dw_user_profile) | 37 |
| 45 | [SYS_PATCH](#table-sys_patch) | 37 |
| 46 | [SYS_PATCH_BOOTSTRAP](#table-sys_patch_bootstrap) | 38 |
| 47 | [SYS_AUDIT_LOG](#table-sys_audit_log) | 39 |
| 48 | [SYS_SESSION](#table-sys_session) | 40 |
| 49 | [JOBC_JOB_DETAILS](#table-jobc_job_details) | 41 |
| 50 | [JOBC_JOB_LISTENERS](#table-jobc_job_listeners) | 41 |
| 51 | [JOBC_TRIGGERS](#table-jobc_triggers) | 42 |
| 52 | [JOBC_SIMPLE_TRIGGERS](#table-jobc_simple_triggers) | 43 |
| 53 | [JOBC_CRON_TRIGGERS](#table-jobc_cron_triggers) | 43 |
| 54 | [JOBC_BLOB_TRIGGERS](#table-jobc_blob_triggers) | 44 |
| 55 | [JOBC_TRIGGER_LISTENERS](#table-jobc_trigger_listeners) | 44 |
| 56 | [JOBC_CALENDARS](#table-jobc_calendars) | 45 |
| 57 | [JOBC_PAUSED_TRIGGER_GRPS](#table-jobc_paused_trigger_grps) | 45 |
| 58 | [JOBC_FIRED_TRIGGERS](#table-jobc_fired_triggers) | 46 |
| 59 | [JOBC_SCHEDULER_STATE](#table-jobc_scheduler_state) | 47 |
| 60 | [JOBC_LOCKS](#table-jobc_locks) | 47 |
| 61 | [SYS_CC_WS](#table-sys_cc_ws) | 48 |
| 62 | [WS_PROFILE](#table-ws_profile) | 48 |
| 63 | [SYS_SLA_DIM_M](#table-sys_sla_dim_m) | 49 |
| 64 | [SYS_SLA_DIM_H](#table-sys_sla_dim_h) | 49 |
| 65 | [SYS_SLA_DIM_D](#table-sys_sla_dim_d) | 50 |
| 66 | [SYS_SLA_ALARM](#table-sys_sla_alarm) | 51 |
| 67 | [SYS_COE_PROPERTY](#table-sys_coe_property) | 52 |
| 68 | [SYS_COE_USER](#table-sys_coe_user) | 52 |
| 69 | [SYS_COE_PAL_WORKSPACE](#table-sys_coe_pal_workspace) | 52 |
| 70 | [SYS_COE_PAL_REPOSITORY](#table-sys_coe_pal_repository) | 53 |
| 71 | [SYS_COE_PAL_SHAPE_COPY](#table-sys_coe_pal_shape_copy) | 54 |
| 72 | [SYS_COE_PAL_SHAPE_PASTE](#table-sys_coe_pal_shape_paste) | 55 |
| 73 | [SYS_COE_PAL_SHAPE_RELATION](#table-sys_coe_pal_shape_relation) | 56 |
| 74 | [SYS_COE_PAL_UPFILE](#table-sys_coe_pal_upfile) | 56 |
| 75 | [SYS_COE_PAL_SHAPE_FILE](#table-sys_coe_pal_shape_file) | 57 |
| 76 | [SYS_COE_PAL_SYSTEMNAME](#table-sys_coe_pal_systemname) | 57 |
| 77 | [SYS_COE_TEAM_PERM](#table-sys_coe_team_perm) | 58 |
| 78 | [SYS_COE_TEAMMEMBER_PERM](#table-sys_coe_teammember_perm) | 58 |
| 79 | [SYS_COE_PAL_USERGROUP](#table-sys_coe_pal_usergroup) | 59 |
| 80 | [SYS_COE_PAL_USERGROUP_PERM](#table-sys_coe_pal_usergroup_perm) | 59 |
| 81 | [SYS_COE_PAL_USERGROUP_ROLE](#table-sys_coe_pal_usergroup_role) | 60 |
| 82 | [SYS_COE_PAL_COMMENT](#table-sys_coe_pal_comment) | 61 |
| 83 | [SYS_COE_PAL_PUBLISH](#table-sys_coe_pal_publish) | 62 |
| 84 | [SYS_COE_PAL_PUBLISH_LIST](#table-sys_coe_pal_publish_list) | 62 |
| 85 | [SYS_COE_PAL_OUTPUT_TASK](#table-sys_coe_pal_output_task) | 63 |
| 86 | [MDM_DEVICE](#table-mdm_device) | 65 |
| 87 | [MDM_WARNING](#table-mdm_warning) | 66 |
| 88 | [MDM_HANDLELOG](#table-mdm_handlelog) | 66 |
| 89 | [MDM_IOS_AUTHENTICATE](#table-mdm_ios_authenticate) | 67 |
| 90 | [MDM_IOS_COMMAND](#table-mdm_ios_command) | 67 |
| 91 | [MDM_POLICY](#table-mdm_policy) | 68 |
| 92 | [MDM_POLICY_INSTALL](#table-mdm_policy_install) | 69 |
| 93 | [MAM_RECOMMEND_APP](#table-mam_recommend_app) | 69 |
| 94 | [MAM_INSTALL](#table-mam_install) | 70 |
| 95 | [MAM_UPDATE](#table-mam_update) | 70 |
| 96 | [MAM_APPUSE](#table-mam_appuse) | 71 |

## 文档约定与 BO 表全局结构

以下内容对应 PDF 第 1 至 2 页；保留原文行次以避免误拆跨行说明。

```text
[PDF 第 1 页]
约定
项 说明
表命名 统一大写，前缀参考统一的分类名，如ORG、WFC_、WFH_、SYS_
字段命名 统一大写，优先推荐不用下划线隔开单词的紧凑方式，命名排除各数据库敏感词
索引命名 统一大写，不允许使用数据库默认给出的名称，规则：
(主键)AWS_表名_PK
(不重复索引)AWS_表名_UN序号
(普通索引)AWS_表名_IND序号
主键字段 每个表必须定义一个主键索引字段
数值类型的ID 采用NUMBER(12)，最大存放9999亿
字符串类型的ID 推荐使用定长的CHAR(36)，存储UUID值（其中ORG、权限相关字符串ID未采
用CHAR类型，目的是兼容外部各种类型的数据）
用户账户名 采用NVARCHAR2(36)
元数据定义ID 同”字符串类型的ID”
常见字段名词汇表 -CREATEUSER 创建人
-CREATETIME 创建日期
-UPDATEUSER 更新人
-UPDATETIME 更新日期
-PROCESSDEFID 流程定义ID
-PROCESSDEFVERID 流程版本ID
-PROCESSINSTID 流程实例ID
-ACTIVITYDEFID 活动定义ID
-TASKINSTID 任务实例ID
-PROCESSGROUPID 流程组ID
注意：以下文档以Oracle数据库为例介绍，主要差异参考如下
Oracle SQLServer MYSQL DB2 Sybase
NVARCHAR2 NVARCHAR -VARCHAR(0~255) NVARCHAR NVARCHAR
-TEXT(0~65535)
NUMBER -TINYINT(1~255) -TINYINT(1~255) -SMALLINT(-327 -SMALLINT(-327
-SMALLINT(-32768 -SMALLINT(-32768 68~32767) 68~32767)
~32767) ~32767) -NUMERIC -NUMERIC
-NUMERIC -NUMERIC
DATE DATETIME DATETIME TIMESTAMP DATETIME
[PDF 第 2 页]
BO 表全局结构
Description
BO模型映射到库表自动创建的系统字段，该字段值由引擎和SDKAPI维护
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 Sequence标识
ORGID NVARCHAR2(36) 单位ID 数据创建人所在单位ID
BINDID CHAR(36) 绑定关系ID 该业务数据的流程（或仅存储）的实例ID
CREATEUSER NVARCHAR2(36) 创建人 数据创建人账户名
CREATEDATE DATETIME 创建日期 数据创建日期
UPDATEUSER NVARCHAR2(36) 修改人 数据最后一次修改人账户名
UPDATEDATE DATETIME 修改日期 数据最后一次修改日期
PROCESSDEFID CHAR(36) 流程定义ID 该业务数据的流程（或仅存储）的模型定义
ISEND NUMBER(1) 是否结束 如果是流程驱动，流程是否已结束
... 由BO建模工具管理的业务字段
Index
索引名称 类型 字段
AWS_%BONAME%_PK PK ID
AWS_%BONAME%_IND1 Index CREATEDATE
... 由BO建模工具管理的索引
[PDF 第 3 页]
流程控制表
```

<a id="table-wfc_process"></a>

## 1 WFC_PROCESS 流程实例

来源：PDF 第 3–4 页。

```text
Description
流程实例数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 流程实例ID UUID标识，UUIDGener.getUUID()
BUSINESSKEY NVARCHAR2(255) 业务主键 业务标识，外部业务系统的主键，不重复
PROCESSDEFID CHAR(36) 流程定义ID 该定义控制这个实例的所有行为和特性
PROCESSDEFVERID CHAR(36) 流程主版本ID 一组不同版本的流程定义，主版本ID相同
CONTROLSTATE NVARCHAR2(32) 实例控制状态 Active：活动(运行中)
Suspend：挂起(暂停)
End：结束(正常)
Terminate：终止+结束(异常，
terminateEventDefinition)
terminateAndCompensate：终止+补偿+
结束(异常，terminateEventDefinition)
PROCESSGROUPID CHAR(36) 流程组ID 场景，可以包含一个或多个流程模型的主版本
PROCESSTITLE NVARCHAR2(255) 实例标题
STARTACTIVITYID CHAR(36) 开始事件定义ID
STARTTASKINSTID CHAR(36) 开始实例ID
STARTTIME DATETIME 启动时间
PROCESSPROFILEID CHAR(36) 子流程配置ID PARENTPROCESSINSTID>0时有效
PROCESSINSTTYPE NUMBER(1) 子流程实例类型 实例类型，1-本地；2-远程；3-外部进程
PARENTPROCESSINSTID CHAR(36) 父流程实例ID
PARENTTASKINSTID CHAR(36) 父任务实例ID
SECURITYLAYER NUMBER(1) 保密级别 0：普通
1：秘密
2：机密
CREATEUSER NVARCHAR2(36) 创建者
CREATETIME DATETIME 创建时间
[续 PDF 第 4 页]
CREATEUSERORGID NVARCHAR2(36) 创建者所在组织ID 如果纯系统类流程，允许无创建人身份信息
CREATEUSERDEPTID NVARCHAR2(36) 创建者部门ID 如果纯系统类流程，允许无创建人身份信息
CREATEUSERROLEID NVARCHAR2(36) 创建者角色ID 如果纯系统类流程，允许无创建人身份信息
CREATEUSERLOCATION NVARCHAR2(255) 创建者部门全路径 如果纯系统类流程，允许无创建人身份信息
ENDACTIVITYID CHAR(36) 结束事件定义ID
ENDTIME DATETIME 结束时间
ISPROCESS NUMBER(1) 是否流程实例 0：否(UWV数据驱动的实例),1：是
ISSTART NUMBER(1) 是否启动
ISEND NUMBER(1) 是否结束
ISASYNC NUMBER(1) 是否异步执行
ISEXCEPTION NUMBER(1) 是否异常
ISOVERTIME NUMBER(1) 是否超时
ISEXISTSUBPROC NUMBER(1) 是否存在子流程 0:不存在,1:存在
COSTTTIME NUMBER(12) 执行耗时 单位毫秒
EXPIRETIME NUMBER(12) 超时时间 单位毫秒
REMARK NVARCHAR2(255) 备注信息
IOBD CHAR(36) 业务域ID InstanceOfBusinessDomain
IOR CHAR(36) 组织区域ID InstanceOfRegional
IOS CHAR(36) 系统ID InstanceOfSystem
IOC CHAR(36) 自定义分类ID InstanceOfCustomize
EXT1 NVARCHAR2(64) 扩展参数1
EXT2 NVARCHAR2(128) 扩展参数2
EXT3 NVARCHAR2(255) 扩展参数3
REMINDTIMES NUMBER(2) 流程总催办次数
Index
索引名称 类型 字段
AWS_WFC_PROCESS_PK PK ID
AWS_WFC_PROCESS_UN1 Unique BUSINESSKEY
AWS_WFC_PROCESS_IND1 Index PROCESSDEFID
AWS_WFC_PROCESS_IND2 Index PROCESSGROUPID
AWS_WFC_PROCESS_IND3 Index CONTROLSTATEISPROCESS
AWS_WFC_PROCESS_IND4 Index CREATEUSER
AWS_WFC_PROCESS_IND5 Index PARENTPROCESSINSTID
AWS_WFC_PROCESS_IND6 Index STARTTIME
```

<a id="table-wfc_task"></a>

## 2 WFC_TASK 任务实例

来源：PDF 第 5–7 页。

```text
Description
活动的任务实例数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 任务实例ID UUID标识，UUIDGener.getUUID()
PARENTTASKINSTID CHAR(36) 父任务实例ID
SCOPEID CHAR(36) 范围ID 一次节点实例化所产生的任务范围
ACTIVITYTYPE NVARCHAR2(36) 活动类型 -类型等于EAI，为非BPMN的外部任务
-否则类型=BPMN2Activiti元素名
ACTIVITYDEFID CHAR(36) 活动定义ID
PROCESSINSTID CHAR(36) 流程实例ID
PROCESSDEFID CHAR(36) 流程定义ID 该定义控制这个实例的所有行为和特性
PROCESSDEFVERID CHAR(36) 流程主版本ID 一组不同版本的流程定义，主版本ID相同
PROCESSGROUPID CHAR(36) 流程组ID 可以包含一个或多个流程模型的主版本
DISPATCHID CHAR(36) 多例调度ID
TASKTITLE NVARCHAR2(255) 任务标题
TASKSTATE NUMBER(2) 任务类型 1：常规待办任务
2：只读传阅任务【不影响流程推进】
3：待办任务，从哪来回哪去
4：只读等待任务，如等待作者修改
9：系统通知任务【不影响流程推进】
11：加签任务
CONTROLSTATE NVARCHAR2(16) 实例控制状态 Active：活动（运行中）
Suspend：挂起（暂停）
Error：系统异常（非人类任务）
Complete：完成【H 表使用】
Compensate：补偿【H 表使用】
Delete：删除【H 表使用】
Cancel：取消【H 表使用】
Terminate：终止结束【H 表使用】
PRIORITY NUMBER(1) 优先级 0：低
1：无
2：中
3：高
OWNER NVARCHAR2(36) 任务创建
TARGET NVARCHAR2(36) 任务执行
[续 PDF 第 6 页]
CLAIMTYPE NUMBER(1) 任务认领类型 0：常规,无需认领
1：Company,待认领-->TARGET
2：Department,待认领-->TARGET
3：Role,待认领-->TARGET
4：Team,待认领-->TARGET
-1：待认领
CLAIMRESOURCEID NVARCHAR2(36) 任务认领资源ID
DUETIME DATETIME 到期时间 任务处理期限，可以为空
BEGINTIME DATETIME 开始时间
BEGINENGINENODE NVARCHAR2(90) 任务创建在服务节点
READTIME DATETIME 任务读取时间
READSTATE NUMBER(1) 是否已读
OWNERDEPTID NVARCHAR2(36) 创建人所在部门ID
TARGETDEPTID NVARCHAR2(36) 办理人所在部门ID 当前任务办理人的信息
TARGETCOMPANYID NVARCHAR2(36) 办理人所在单位ID 当前任务办理人的信息
TARGETROLEID NVARCHAR2(36) 办理人角色ID 当前任务办理人的信息
ISMONITOR NUMBER(1) 是否监控
ISASYNC NUMBER(1) 是否异步执行
EXCEPTIONERR NVARCHAR2(255) 异常信息
IOBD CHAR(36) 业务域ID InstanceOfBusinessDomain
IOR CHAR(36) 组织区域ID InstanceOfRegional
IOS CHAR(36) 系统ID InstanceOfSystem
IOC CHAR(36) 自定义分类ID InstanceOfCustomize
EXT1 NVARCHAR2(64) 扩展数据1 -如果EAI任务为产生任务的系统名简称
EXT2 NVARCHAR2(128) 扩展数据2 -如果该任务是EAI任务，存储外部标识
EXT3 NVARCHAR2(255) 扩展数据3 -如果该任务是EAI任务，存储动作参数
DELAYTIMES NUMBER(12) 任务延期时间(毫秒）
REMINDTIMES NUMBER(2) 任务总催办次数
Index
索引名称 类型 字段
AWS_WFC_TASK_PK PK ID
AWS_WFC_TASK_IND1 Index PROCESSINSTID
AWS_WFC_TASK_IND2 Index PROCESSGROUPID
AWS_WFC_TASK_IND3 Index ACTIVITYDEFID
[续 PDF 第 7 页]
AWS_WFC_TASK_IND4 Index OWNER
AWS_WFC_TASK_IND5 Index TARGET
AWS_WFC_TASK_IND6 Index TASKTITLE,TASKSTATE
AWS_WFC_TASK_IND7 Index READSTATEBEGINTIME
AWS_WFC_TASK_IND8 Index CLAIMTYPE,CLAIMRESOURCEID
```

<a id="table-wfc_transition"></a>

## 3 WFC_TRANSITION 状态转移控制

来源：PDF 第 7 页。

```text
Description
任务转移控制表
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
PROCESSDEFID CHAR(36) 流程定义ID
SOURCEDEFID CHAR(36) 源活动定ID
SOURCETYPE NVARCHAR2(36) 源活动类型
SEQUENCEFLOWDEFID CHAR(36) 转移连线定义ID
TARGETDEFID CHAR(36) 目标活动定义ID
TARGETTYPE NVARCHAR2(36) 目标活动类型
ISACTIVE NUMBER(1) 是否活动
CREATETIME DATETIME 创建时间
Index
索引名称 类型 字段
AWS_WFC_TRANSITION_PK PK ID
AWS_WFC_TRANSITION_IND1 Index PROCESSINSTID,TASKINSTID
```

<a id="table-wfc_var"></a>

## 4 WFC_VAR 流程变量

来源：PDF 第 7–8 页。

```text
Description
流程全局和SCOPE范围的流程变量实例数据
[续 PDF 第 8 页]
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
VARSCOPE NVARCHAR2(128) 有效范围
VARNAME NVARCHAR2(128) 变量名
VALUETYPE NVARCHAR2(255) 值类型
TEXTVALUE NVARCHAR2(2000) 变量值 字符串值
LONGVALUE NUMBER(19,0) 变量值 整数值、布尔值(0/1)
DOUBLEVALUE NUMBER(*,10) 变量值 双精度数值
CREATETIME DATETIME 创建时间
UPDATETIME DATETIME 更新时间
Index
索引名称 类型 字段
AWS_WFC_VAR_PK PK ID
AWS_WFC_VAR_IND1 Index PROCESSINSTID,VARNAME,VARSCOPE
```

<a id="table-wfc_taskmid"></a>

## 5 WFC_TASKMID 多例任务调度

来源：PDF 第 8–9 页。

```text
Description
多例任务(串签/并签)调度控制数据，MID=MultipleInstancesDispatch
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
PROCESSDEFID CHAR(36) 流程定义ID
PROCESSDEFVERID CHAR(36) 流程主版本ID
ACTIVITYDEFID CHAR(36) 活动定义ID
OWNER NVARCHAR2(36) 任务创建
OWNERDEPTID NVARCHAR2(36) 创建人所在部门ID
TARGET NVARCHAR2(36) 任务执行
[续 PDF 第 9 页]
TARGETDEPTID NVARCHAR2(36) 执行人所在部门ID
TARGETCOMPANYID NVARCHAR2(36) 执行人所在单位ID
TARGETROLEID NVARCHAR2(36) 执行人角色ID
DISPATCHSTATE NUMBER(2) 调度状态 0：等待创建任务
1：已创建任务
2：创建的任务已结束
PRIORITY NUMBER(1) 优先级
DUETIME DATETIME 到期时间 任务处理期限，可以为空
ORDERINDEX NUMBER(4) 排序调度顺序
Index
索引名称 类型 字段
AWS_WFC_TASKMID_PK PK ID
AWS_WFC_TASKMID_IND1 Index PROCESSINSTID,TASKINSTID
AWS_WFC_TASKMID_IND2 Index TASKINSTID
```

<a id="table-wfc_commenttemp"></a>

## 6 WFC_COMMENTTEMP 用户暂存的审批信息

来源：PDF 第 9 页。

```text
Description
记录用户暂存的任务审批留言，这是一个临时表
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
ACTIONNAME NVARCHAR2(128) 审核菜单名
MSG NVARCHAR2(2000) 留言信息
FILES NVARCHAR2(2000) 留言附件
Index
索引名称 类型 字段
AWS_WFC_COMMENTTEMP_PK PK ID
AWS_WFC_COMMENTTEMP_IND1 Index TASKINSTID
```

<a id="table-wfc_comment"></a>

## 7 WFC_COMMENT 任务审批记录

来源：PDF 第 10 页。

```text
Description
记录任务审批留言数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
CREATEDATE DATETIME 记录日期
CREATEUSER NVARCHAR2(36) 创建人
DEPTNAME NVARCHAR2(128) 部门名称
POSITIONNAME NVARCHAR2(64) 岗位名称
ACTIONNAME NVARCHAR2(128) 审核菜单名
ACTIVITYNAME NVARCHAR2(128) 节点名称
MSG NVARCHAR2(2000) 留言信息
FILES NVARCHAR2(2000) 留言附件
Index
索引名称 类型 字段
AWS_WFC_COMMENT_PK PK ID
AWS_WFC_COMMENT_IND1 Index PROCESSINSTID
AWS_WFC_COMMENT_IND2 Index TASKINSTID
```

<a id="table-wfc_formfiles"></a>

## 8 WFC_FORMFILES 流程表单附件

来源：PDF 第 10–11 页。

```text
Description
存放各种表单附件 UI 上传的附件描述信息，实际的物理文件被存放到相关 App 的
doccenter/form-ui-file下
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
APPID NVARCHAR2(64) 应用ID 该附件的物理文件存储到哪个app下
[续 PDF 第 11 页]
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID 允许为空
BOID CHAR(36) BO表ID 不允许为空
BONAME NVARCHAR2(64) BO模型名称 不允许为空
BOFIELDNAME NVARCHAR2(36) 字段名 BOID+BOFIELDNAME+FILENAME 相 同
且有多条记录，时间最新的是最新文件版本
CREATEDATE DATETIME 记录日期
CREATEUSER NVARCHAR2(36) 创建人
FILENAME NVARCHAR2(225) 文件名
FILESIZE NUMBER(12) 文件大小 字节数
REMARK NVARCHAR2(225) 文件注释
EXT1 NVARCHAR2(128) 扩展数据1
Index
索引名称 类型 字段
AWS_WFC_FILES_PK PK ID
AWS_WFC_FILES_IND1 Index BOID,BOFIELDNAME
```

<a id="table-wfc_urltoken"></a>

## 9 WFC_URLTOKEN 授权外部系统执行表单

来源：PDF 第 11–12 页。

```text
Description
授权外部系统使用URL打开待办任务，执行表单应用
Table
字段 类型 字段标题 注释
TOKENID NVARCHAR2(72) 主键唯一索引
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
AWSUID NVARCHAR2(36) 账户名
TOKENSTATE NUMBER(1) 状态
ACCESSTIME DATETIME 访问时间
MEMO NVARCHAR2(255) 备注
Index
索引名称 类型 字段
[续 PDF 第 12 页]
AWS_WFC_URLTOKEN_PK PK TOKENID
```

<a id="table-wfh_task"></a>

## 10 WFH_TASK 历史任务实例

来源：PDF 第 12–13 页。

```text
Description
已结束的任务实例数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 任务实例ID UUID标识，UUIDGener.getUUID()
PARENTTASKINSTID CHAR(36) 父任务实例ID
SCOPEID CHAR(36) 范围ID 一次节点实例化所产生的任务范围
ACTIVITYTYPE NVARCHAR2(36) 活动类型 -类型等于EAI，为非BPMN的外部任务
-否则类型=BPMN2Activiti元素名
ACTIVITYDEFID CHAR(36) 活动定义ID
PROCESSINSTID CHAR(36) 流程实例ID
PROCESSDEFID CHAR(36) 流程定义ID
PROCESSDEFVERID CHAR(36) 流程主版本ID
PROCESSGROUPID CHAR(36) 流程组ID
DISPATCHID CHAR(36) 多例调度ID
TASKTITLE NVARCHAR2(225) 任务标题
TASKSTATE NUMBER(2) 任务类型
CONTROLSTATE NVARCHAR2(16) 实例控制状态
PRIORITY NUMBER(1) 优先级
OWNER NVARCHAR2(36) 任务创建
TARGET NVARCHAR2(36) 任务执行
DELEGATEUSER NVARCHAR2(36) 委托执行人 该任务由被委托人执行
CLAIMTYPE NUMBER(1) 任务认领类型
CLAIMRESOURCEID NVARCHAR2(36) 任务认领资源ID
DUETIME DATETIME 到期时间 任务处理期限，可以为空
BEGINTIME DATETIME 开始时间
BEGINENGINENODE NVARCHAR2(90) 任务创建在服务节点
ENDTIME DATETIME 结束时间
ENDENGINENODE NVARCHAR2(90) 任务结束在服务节点
READTIME DATETIME 任务读取时间
[续 PDF 第 13 页]
READSTATE NUMBER(1) 是否已读
OWNERDEPTID NVARCHAR2(36) 创建人所在部门ID
TARGETDEPTID NVARCHAR2(36) 办理人所在部门ID 任务办理人的信息
TARGETCOMPANYID NVARCHAR2(36) 办理人所在单位ID 任务办理人的信息
TARGETROLEID NVARCHAR2(36) 办理人角色ID 任务办理人的信息
ISMONITOR NUMBER(1) 是否监控
ISASYNC NUMBER(1) 是否异步执行
EXCEPTIONERR NVARCHAR2(255) 异常信息
IOBD CHAR(36) 业务域ID InstanceOfBusinessDomain
IOR CHAR(36) 组织区域ID InstanceOfRegional
IOS CHAR(36) 系统ID InstanceOfSystem
IOC CHAR(36) 自定义分类ID InstanceOfCustomize
EXT1 NVARCHAR2(64) 扩展数据1 -如果EAI任务为产生任务的系统名简称
EXT2 NVARCHAR2(128) 扩展数据2 -如果该任务是EAI任务，存储外部标识
EXT3 NVARCHAR2(255) 扩展数据3 -如果该任务是EAI任务，存储动作参数
ISUNDO NUMBER(1) 是否可收回
COSTTTIME NUMBER(12) 执行耗时 单位毫秒
EXPIRETIME NUMBER(12) 超时时间 单位毫秒
DELAYTIMES NUMBER(12) 任务延期时间(毫秒）
REMINDTIMES NUMBER(2) 任务总催办次数
Index
索引名称 类型 字段
AWS_WFH_TASK_PK PK ID
AWS_WFH_TASK_IND1 Index PROCESSINSTID
AWS_WFH_TASK_IND2 Index PROCESSGROUPID
AWS_WFH_TASK_IND3 Index ACTIVITYDEFID
AWS_WFH_TASK_IND4 Index OWNER
AWS_WFH_TASK_IND5 Index TARGET
AWS_WFH_TASK_IND6 Index TASKTITLE,TASKSTATE
AWS_WFH_TASK_IND7 Index BEGINTIME
AWS_WFH_TASK_IND8 Index ENDTIME
AWS_WFH_TASK_IND9 Index DELEGATEUSER
```

<a id="table-wfh_riskevent"></a>

## 11 WFH_RISKEVENT 风险事件记录(构思阶段，不建库）

来源：PDF 第 14 页。

```text
Description
存放任务在执行过程中记录的风险事件
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
RISKCODE NVARCHAR2(36) 风险事件代码
CREATETIME DATETIME 记录日期
TRIGGERTYPE NUMBER(2) 触发类型 0-人；1-系统
TRIGGERID NVARCHAR2(36) 触发主体 如果是人，为登录账户名
RISKSOURCTYPE NUMBER(1) 风险源类型 0-流程实例；1-任务实例；
RISKSOURCID CHAR(36) 风险源ID 如一个任务实例Id、流程实例Id
```

<a id="table-wfh_transition"></a>

## 12 WFH_TRANSITION 历史状态转移控制数据

来源：PDF 第 14–15 页。

```text
Description
任务转移历史数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
PROCESSDEFID CHAR(36) 流程定义ID
SOURCEDEFID CHAR(36) 源活动定义ID
SOURCETYPE NVARCHAR2(36) 源活动类型
SEQUENCEFLOWDEFID CHAR(36) 连线定义ID
TARGETDEFID CHAR(36) 目标活动定义ID
TARGETTYPE NVARCHAR2(36) 目标活动类型
ISACTIVE NUMBER(1) 是否活动
CREATETIME DATETIME 创建时间
ENDTIME DATETIME 任务结束时间
[续 PDF 第 15 页]
Index
索引名称 类型 字段
AWS_WFH_TRANSITION_PK PK ID
AWS_WFH_TRANSITION_IND1 Index PROCESSINSTID,TASKINSTID
AWS_WFH_TRANSITION_IND2 TASKINSTID
```

<a id="table-wfh_var"></a>

## 13 WFH_VAR 历史流程变量

来源：PDF 第 15 页。

```text
Description
流程全局和SCOPE范围的流程变量实例历史数据
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
VARSCOPE NVARCHAR2(128) 有效范围
VARNAME NVARCHAR2(128) 变量名称
VALUETYPE NVARCHAR2(255) 值类型
TEXTVALUE NVARCHAR2(2000) 变量值 字符串值
LONGVALUE NUMBER(19,0) 变量值 整数值、布尔值(0/1)
DOUBLEVALUE NUMBER(*,10) 变量值 双精度数值
CREATETIME DATETIME 创建时间
UPDATETIME DATETIME 更新时间
Index
索引名称 类型 字段
AWS_WFH_VAR_PK PK ID
AWS_WFH_VAR_IND1 Index PROCESSINSTID,VARNAME
```

<a id="table-wfh_comment"></a>

## 14 WFH_COMMENT 任务审批历史记录

来源：PDF 第 15–16 页。

```text
Description
记录流程结束后的任务审批留言数据
Table
[续 PDF 第 16 页]
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
CREATEDATE DATETIME 记录日期
CREATEUSER NVARCHAR2(36) 创建人
DEPTNAME NVARCHAR2(128) 部门名称
POSITIONNAME NVARCHAR2(64) 岗位名称
ACTIONNAME NVARCHAR2(128) 审核菜单名
ACTIVITYNAME NVARCHAR2(128) 节点名称
MSG NVARCHAR2(2000) 留言信息
Index
索引名称 类型 字段
AWS_WFH_COMMENT_PK PK ID
AWS_WFH_COMMENT_IND1 Index PROCESSINSTID
AWS_WFH_COMMENT_IND2 Index TASKINSTID
```

<a id="table-wfh_formsnapshot"></a>

## 15 WFH_FORMSNAPSHOT 表单数据版本快照

来源：PDF 第 16–17 页。

```text
Description
表单数据历史版本快照
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
PROCESSDEFID CHAR(36) 流程定义ID
ACTIVITYDEFID CHAR(36) 活动定义ID
AUTHORUID NVARCHAR2(36) 表单操作人
AUTHORNAME NVARCHAR2(36) 操作人姓名
RECORDTIME DATETIME 记录日期
FORMID CHAR(36) 表单模型ID
[续 PDF 第 17 页]
VNAME NVARCHAR2(128) 表单名称或其他简称
Index
索引名称 类型 字段
AWS_WFH_FORMSNAPSHOT_PK PK ID
AWS_WFH_FORMSNAPSHOT_IND1 Index PROCESSINSTID
```

<a id="table-wfh_formprint"></a>

## 16 WFH_FORMPRINT 表单打印历史

来源：PDF 第 17 页。

```text
Description
对表单打印操作有审计要求的操作记录
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引 UUID标识，UUIDGener.getUUID()
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
PRINTTIME DATETIME 打印时间
USERID NVARCHAR2(36) 操作人
USERNAME NVARCHAR2(36) 操作人姓名
IPADD NVARCHAR2(128) IP 地址
Index
索引名称 类型 字段
AWS_WFH_FORMPRINT_PK PK ID
AWS_WFH_FORMPRINT_IND1 Index PROCESSINSTID,TASKINSTID
```

<a id="table-wfh_urltoken"></a>

## 17 WFH_URLTOKEN 历史授权外部系统执行表单

来源：PDF 第 17–18 页。

```text
Description
授权和操作日志
Table
字段 类型 字段标题 注释
TOKENID NVARCHAR2(72) 主键唯一索引 UUID标识，UUIDGener.getUUID()
[续 PDF 第 18 页]
PROCESSINSTID CHAR(36) 流程实例ID
TASKINSTID CHAR(36) 任务实例ID
AWSUID NVARCHAR2(36) 账户名
TOKENSTATE NUMBER(1) 状态
MEMO NVARCHAR2(2000) 备注
Index
索引名称 类型 字段
AWS_WFH_URLTOKEN_PK PK TOKENID
```

<a id="table-sysflowurge"></a>

## 18 SYSFLOWURGE 例外处理日志（待规划）

来源：PDF 第 18–19 页。

```text
Description
Table
字段 类型 字段标题 注释
ID NUMBER
BIND_ID NUMBER 绑定的流程标识
STEP_NO NUMBER 流程节点序号
STEP_TONO NUMBER 流程节点
URGE_CONTENT NVARCHAR2
ARCHIVES NVARCHAR2
ISDISPLAY NUMBER 是否显示
FLOW_ID NUMBER 流程标识
Index
索引名称 类型 字段
AWSFLOWURGE_ID PK ID
[续 PDF 第 19 页]
组织结构表
```

<a id="table-orgcompany"></a>

## 19 ORGCOMPANY 单位

来源：PDF 第 19 页。

```text
Description
单位信息，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
COMPANYNO NVARCHAR2(64) 单位编号
COMPANYNAME NVARCHAR2(128) 单位名称
ORDERINDEX NUMBER(6) 显示顺序
WORKCANLENDAR NVARCHAR2(36) 工作日历
COMPANYTYPE NVARCHAR2(20) 单位类型
COMPANYDESC NVARCHAR2(225) 单位描述
LOOKANDFEEL NVARCHAR2(64) 主题风格 空或一个主题风格AppId
EXT1 NVARCHAR2(64) 扩展属性1
EXT2 NVARCHAR2(128) 扩展属性2
Index
索引名称 类型 字段
AWS_ORGCOMPANY_PK PK ID
```

<a id="table-orgdepartment"></a>

## 20 ORGDEPARTMENT 部门

来源：PDF 第 19–20 页。

```text
Description
部门信息，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
[续 PDF 第 20 页]
PARENTDEPARTMENTID NVARCHAR2(36) 上级部门ID
DEPARTMENTNAME NVARCHAR2(128) 部门名称
ORDERINDEX NUMBER(6) 显示顺序 同一父部门下的显示顺序
DEPARTMENTDESC NVARCHAR2(225) 部门介绍
DEPARTMENTNO NVARCHAR2(64) 部门编码
LAYER NUMBER(3) 部门层级
ADMINISTRATORS NVARCHAR2(225) 部门二级管理员 及下级部门，多个空格隔开
DEPARTMENTZONE NVARCHAR2(64) 部门所在区域 管理属性
COMPANYID NVARCHAR2(36) 所在单位ID 冗余存储
OUTERID NVARCHAR2(512) 外部ID 如果该部门来自外部数据源同步
WORKCANLENDAR NVARCHAR2(36) 工作日历
EXT1 NVARCHAR2(64) 扩展字段1
EXT2 NVARCHAR2(128) 扩展字段2
ISUNIT NUMBER(1) 是否用作单位 将一个部门作为一个单位处理
默认值：0，普通部门；1，作为单位使用
Index
索引名称 类型 字段
AWS_ORGDEPARTMENT_PK PK ID
```

<a id="table-orgrole"></a>

## 21 ORGROLE 角色

来源：PDF 第 20–21 页。

```text
Description
角色定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
ROLENO NVARCHAR2(36) 角色代码
ROLENAME NVARCHAR2(128) 角色名称
ORDERINDEX NUMBER(6) 显示顺序 该分类下的显示顺序
CATEGORYNAME NVARCHAR2(64) 分类名
LOOKANDFEEL NVARCHAR2(64) 主题风格 空或一个主题风格AppId
Index
[续 PDF 第 21 页]
索引名称 类型 字段
AWS_ORGROLE_PK PK ID
AWS_ORGROLE_UN1 Unique ROLENAME,CATEGORYNAME
```

<a id="table-orgteam"></a>

## 22 ORGTEAM 小组

来源：PDF 第 21 页。

```text
Description
小组定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
TEAMNAME NVARCHAR2(128) 小组名称
ORDERINDEX NUMBER(6) 显示顺序
TEAMTYPE NUMBER(2) 小组类型
CLOSED NUMBER(1) 是否关闭
CREATEUSER NVARCHAR2(36) 创建者 不能为空
PARENTID NVARCHAR2(36) 父ID 存放一个TeamId，用于形成父子结构
默认值：0
ISGROUP NUMBER(1) 是否为一个分组 在树形结构中，表示该数据仅作为一个分组
信息，预留字段
默认值：0
Index
索引名称 类型 字段
AWS_ORGTEAM_PK PK ID
AWS_ORGTEAM_UN1 Unique TEAMNAME
```

<a id="table-orgteam_member"></a>

## 23 ORGTEAM_MEMBER 小组成员

来源：PDF 第 21–22 页。

```text
Description
小组成员定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
[续 PDF 第 22 页]
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
TEAMID NVARCHAR2(36) 小组ID
USERID NVARCHAR2(36) 账户名
MEMBERTYPE NUMBER(2) 成员类型
ORDERINDEX NUMBER(6) 小组内显示顺序 该小组内的显示顺序
Index
索引名称 类型 字段
AWS_ORGTEAM_MEMEBER_PK PK ID
AWS_ORGTEAM_MEMEBER_UN1 Unique TEAMID,USERID
```

<a id="table-orguser"></a>

## 24 ORGUSER 账户

来源：PDF 第 22–23 页。

```text
Description
人员账户信息，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) 内部注册Id UUID标识，UUIDGener.getUUID()。平台
内部对用户进行高安全操作（如删、改）或
构建Web端变量（如树节点Id）时使用该
值
USERNO NVARCHAR2(36) 员工编号
USERID NVARCHAR2(36) 登录帐户名 该值为AWS平台上层及业务解决方案引用
账户的唯一标识
USERNAME NVARCHAR2(36) 姓名
ORDERINDEX NUMBER(6) 显示顺序 在该部门内的显示顺序
PASSWORD NVARCHAR2(64) 口令
CLOSED NUMBER(1) 是否被注销 0：激活
1：注销
DEPARTMENTID NVARCHAR2(36) 主部门ID
ROLEID NVARCHAR2(36) 主角色ID
ISMANAGER NUMBER(1) 是否管理者
WORKCANLENDAR NVARCHAR2(40) 工作日历
[续 PDF 第 23 页]
POSITION_NO NVARCHAR2(16) 职务编号
POSITION_NAME NVARCHAR2(32) 职务名称
POSITION_LAYER NVARCHAR2(32) 职等级次
OFFICETEL NVARCHAR2(30) 办公电话
OFFICEFAX NVARCHAR2(30) 办公传真
MOBILE NVARCHAR2(30) 手机号码
EMAIL NVARCHAR2(36) 电子邮件
USERIP NVARCHAR2(225) 允许登录的IP段
ISSINGLELOGIN NUMBER(1) 帐户单点登录
WORK_STATUS NVARCHAR2(32) 工作状态
SESSIONTIME NUMBER(3) 空闲会话时间
OUTERID NVARCHAR2(512) 外部ID 如果该账户来自外部数据源同步
WECHAT NVARCHAR2(64) 微信号 存放该账号微信号（暂时内部使用）
WECHATEID NVARCHAR2(64) 企业微信号Id 在微信企业号通讯录的Id（暂时内部使用）
EXT1 NVARCHAR2(64) 扩展
EXT2 NVARCHAR2(64) 扩展
EXT3 NVARCHAR2(64) 扩展
EXT4 NVARCHAR2(128) 扩展
EXT5 NVARCHAR2(128) 扩展
REPORTTO NVARCHAR2(36) 汇报人 一个账户名。如果为空在流程路由主管时按
部门主管寻找汇报人，如果不为空则该账户
为特定的汇报人（主管）
Index
索引名称 类型 字段
AWS_ORGUSER_PK PK ID
AWS_ORGUSER_UN1 Unique USERID
```

<a id="table-orgusermap"></a>

## 25 ORGUSERMAP 兼任

来源：PDF 第 23–24 页。

```text
Description
账户兼任角色定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
[续 PDF 第 24 页]
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
USERID NVARCHAR2(36) 登录帐户名
DEPARTMENTID NVARCHAR2(36) 兼任部门ID
ROLEID NVARCHAR2(36) 兼任角色ID
ISMANAGER NUMBER(1) 是否管理者
ISSHOW NUMBER(1) 是否显示
Index
索引名称 类型 字段
AWS_ORGUSERMAP_PK PK ID
```

<a id="table-vorgunit"></a>

## 26 VORGUNIT 虚拟单位

来源：PDF 第 24 页。

```text
Description
虚拟单位定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) 主键 UUID标识，UUIDGener.getUUID()
RDEPTID NVARCHAR2(36) 关联实体部门ID
UNITNAME NVARCHAR2(128) 虚拟组织名称
ADMINISTRATORS NVARCHAR2(225) 二级管理员账户
UNITGROUP NVARCHAR2(32) 分类
UNITDESC NVARCHAR2(225) 简单描述
1：注销
STATUS NUMBER(1) 状态
0：正常
EXT1 NVARCHAR2(64) 扩展
EXT2 NVARCHAR2(64) 扩展
EXT3 NVARCHAR2(64) 扩展
EXT4 NVARCHAR2(128) 扩展
EXT5 NVARCHAR2(128) 扩展
Index
索引名称 类型 字段
AWS_VORGUNIT_PK PK ID
```

<a id="table-vorgdept"></a>

## 27 VORGDEPT 虚拟部门

来源：PDF 第 25 页。

```text
Description
虚拟部门定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) 主键 UUID标识，UUIDGener.getUUID()
DEPARTMENTNAME NVARCHAR2(128) 部门名称
UNITID NVARCHAR2(36) 所在虚拟组织ID
PARENTDEPARTMENTID NVARCHAR2(36) 上级部门ID
DEPARTMENTNO NVARCHAR2(64) 部门编码
LAYER NUMBER(3) 部门层级
ORDERINDEX NUMBER(6) 显示顺序 同一父部门下的显示顺序
EXT1 NVARCHAR2(64) 扩展
EXT2 NVARCHAR2(64) 扩展
EXT3 NVARCHAR2(64) 扩展
EXT4 NVARCHAR2(128) 扩展
EXT5 NVARCHAR2(128) 扩展
Index
索引名称 类型 字段
AWS_VORGDEPT_PK PK ID
```

<a id="table-vorguser"></a>

## 28 VORGUSER 虚拟用户

来源：PDF 第 25–26 页。

```text
Description
虚拟用户定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) 主键 UUID标识，UUIDGener.getUUID()
USERID NVARCHAR2(36) 账户名
DEPARTMENTID NVARCHAR2(36) 部门ID
ROLEID NVARCHAR2(36) 角色ID
[续 PDF 第 26 页]
0：否
ISMANAGER NUMBER(1) 是否管理者
1：是
ORDERINDEX NUMBER(5) 显示顺序 同一部门下的显示顺序
EXT1 NVARCHAR2(64) 扩展
EXT2 NVARCHAR2(64) 扩展
EXT3 NVARCHAR2(64) 扩展
EXT4 NVARCHAR2(128) 扩展
EXT5 NVARCHAR2(128) 扩展
Index
索引名称 类型 字段
AWS_VORGUSER_PK PK ID
权限表
```

<a id="table-sys_ac"></a>

## 29 SYS_AC 通用访问控制

来源：PDF 第 26 页。

```text
Description
存放AC控制数据，资源实例ID和访问模式组合成最小颗粒的权限，授权给分配实例
对象。该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
RESOURCETYPE NVARCHAR2(64) 资源类别 如Platform.StartProcess、AbcApp.KMCard
RESOURCEID NVARCHAR2(36) 资源实例ID 如processDefId
ASSIGNMENTTYPE NVARCHAR2(16) 分配类型 company、department、user、role、team
ASSIGNMENTID NVARCHAR2(36) 分配对象ID 如CompanyId、RoleId
ACCESSMODE NUMBER(2) 自定义访问模式 一个场景支持0-99种访问模式
Index
索引名称 类型 字段
AWS_SYS_AC_PK PK ID
```

<a id="table-sys_permission"></a>

## 30 SYS_PERMISSION 权限

来源：PDF 第 27 页。

```text
Description
权限组定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
CATEGORYNAME NVARCHAR2(64) 分类名称
PERMISSIONNAME NVARCHAR2(128) 权限组名称
PERMISSIONDESC NVARCHAR2(225) 权限组说明
ISSYSTEM NUMBER(1) 是否系统类 0=普通；1-系统（不允许删除）
Index
索引名称 类型 字段
AWS_SYS_PERMISSION_PK PK ID
```

<a id="table-sys_permissionlist"></a>

## 31 SYS_PERMISSIONLIST 权限资源列表

来源：PDF 第 27–28 页。

```text
Description
资源ID和访问模式组合成一个最小颗粒的权限，该表被缓存管理，AWSBPM服务启
动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
PERMISSIONID NVARCHAR2(36) 权限组定义ID
RESOURCETYPE NVARCHAR2(64) 资源类型 如ProcessModel、HighSecurity
RESOURCEID NVARCHAR2(128) 资源实例ID 如导航菜单ID、密级类型
ACCESSMODE NUMBER(2) 访问模式 权限=资源实例+访问模式
Index
索引名称 类型 字段
AWS_SYS_PERMISSIONLIST_PK PK ID
[续 PDF 第 28 页]
AWS_SYS_PERMISSIONLIST_UN1 Unique PERMISSIONID,RESOURCETYPE,RESOURCEID,AC
CESSMODE
```

<a id="table-sys_permissionassn"></a>

## 32 SYS_PERMISSIONASSN 权限分配

来源：PDF 第 28 页。

```text
Description
为角色分配权限组，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getUUID()
ASSIGNMENTTYPE NVARCHAR2(16) 分配类型 role,user,process
ASSIGNMENTID NVARCHAR2(36) 分配对象实例ID
PERMISSIONID NVARCHAR2(36) 权限组定义ID
Index
索引名称 类型 字段
AWS_SYS_PERMISSIONASSN_PK PK ID
AWS_SYS_PERMISSIONASSN_UN1 Unique ASSIGNMENTTYPE,ASSIGNMENTID,PERMISSIONID
```

<a id="table-sys_delegation"></a>

## 33 SYS_DELEGATION 任务委托申请存根

来源：PDF 第 28–29 页。

```text
Description
存放用户创建的委托申请，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(36) UUID标识，UUIDGener.getUUID()
APPLICANTUSER NVARCHAR2(36) 委托人账户
DELEGATEUSER NVARCHAR2(255) 代理人账户 多个空格隔开
SCOPETYPE CHAR(1) 委托类型 0-全部任务；1-指定的范围
DELEGATEREASON NVARCHAR2(255) 委托申请原因
BEGINTIME DATETIME 生效时间
ENDTIME DATETIME 失效时间
CREATETIME DATETIME 创建时间
[续 PDF 第 29 页]
PROCESSINSTID CHAR(36) 流程实例ID 如果该申请由流程审批
Index
索引名称 类型 字段
AWS_SYS_DELEGATION_PK PK ID
```

<a id="table-sys_delegationscope"></a>

## 34 SYS_DELEGATIONSCOPE 任务委托范围

来源：PDF 第 29–30 页。

```text
Description
存放指定的任务委托范围，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(36) UUID标识，UUIDGener.getUUID()
PID CHAR(36) 委托申请ID
RESOURCETYPE CHAR(1) 资源类型 0-流程模型；1-外部任务
RESOURCEID NVARCHAR2(36) 资源标识 如流程模型ID
Index
索引名称 类型 字段
AWS_SYS_DELEGATIONSCOP_PK PK ID
[续 PDF 第 30 页]
门户表
```

<a id="table-sys_nav_system"></a>

## 35 SYS_NAV_SYSTEM 子系统

来源：PDF 第 30 页。

```text
Description
一级菜单，子系统定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getObjectId()
SYSTEMNAME NVARCHAR2(128) 系统名称
ORDERINDEX NUMBER(3) 显示顺序
LINKURL NVARCHAR2(200) 功能URL地址
LINKTARGET NVARCHAR2(36) 链接目标
ICON16 NVARCHAR2(220) 小图片 一个URL资源，规格：16*16
ICON64 NVARCHAR2(220) 中图片 一个URL资源，规格：64*64
ICON96 NVARCHAR2(220) 大图片 一个URL资源，规格：96*96
NAVDESC NVARCHAR2(220) 简要说明
APPID NVARCHAR2(64) 应用ID 只读
ISHIDDEN NUMBER(1) 是否隐藏桌面 当主题风格支持Portal桌面时有效
ISACTIVITY NUMBER(1) 是否启用 如果关闭或该应用被卸载，置为0
PORTALLAYOUT NVARCHAR2(32) 桌面布局风格 当主题风格支持Portal桌面时有效
PORTALLOCKED NVARCHAR2(128) 桌面内容锁定 当主题风格支持Portal桌面时有效
NOTIFIER NVARCHAR2(128) 气泡信息推送 一个接口实现类，被特定的风格支持
Index
索引名称 类型 字段
AWS_SYS_NAV_SYSTEM_PK PK ID
```

<a id="table-sys_nav_directory"></a>

## 36 SYS_NAV_DIRECTORY 功能目录

来源：PDF 第 31 页。

```text
Description
二级菜单，功能目录定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getObjectId()
SYSTEMID NVARCHAR2(36) 系统ID
DIRECTORYNAME NVARCHAR2(128) 目录名称
ORDERINDEX NUMBER(3) 显示顺序 同级显示顺序
LINKURL NVARCHAR2(200) 功能URL地址
LINKTARGET NVARCHAR2(36) 链接目标
ICON16 NVARCHAR2(220) 小图片 一个URL资源，规格：16*16
ICON64 NVARCHAR2(220) 中图片 一个URL资源，规格：64*64
ICON96 NVARCHAR2(220) 大图片 一个URL资源，规格：96*96
NAVDESC NVARCHAR2(220) 简要说明
APPID NVARCHAR2(64) 应用ID 只读
ISACTIVITY NUMBER(1) 是否启用 如果关闭或该应用被卸载，置为0
NOTIFIER NVARCHAR2(128) 气泡信息推送 一个接口实现类，被特定的风格支持
EXT1 NVARCHAR2(200) 扩展
EXT2 NVARCHAR2(200) 扩展
Index
索引名称 类型 字段
AWS_SYS_NAV_DIRECTORY_PK PK ID
```

<a id="table-sys_nav_function"></a>

## 37 SYS_NAV_FUNCTION 功能

来源：PDF 第 31–32 页。

```text
Description
三级菜单，功能定义，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getObjectId()
[续 PDF 第 32 页]
DIRECTORYID NVARCHAR2(36) 目录ID
FUNCTIONNAME NVARCHAR2(200) 功能名称
LINKURL NVARCHAR2(200) 功能URL地址
LINKTARGET NVARCHAR2(20) 链接目标
ICON16 NVARCHAR2(220) 小图片 一个URL资源，规格：16*16
ICON64 NVARCHAR2(220) 中图片 一个URL资源，规格：64*64
ICON96 NVARCHAR2(220) 大图片 一个URL资源，规格：96*96
NAVDESC NVARCHAR2(220) 简要说明
APPID NVARCHAR2(64) 应用ID 只读
ORDERINDEX NUMBER(3) 显示顺序 同级显示顺序
ISACTIVITY NUMBER(1) 是否启用 如果关闭或该应用被卸载，置为0
NOTIFIER NVARCHAR2(128) 气泡信息推送 一个接口实现类，被特定的风格支持
EXT1 NVARCHAR2(200) 扩展
EXT2 NVARCHAR2(200) 扩展
Index
索引名称 类型 字段
AWS_SYS_NAV_FUNCTION_PK PK ID
```

<a id="table-sys_portlet"></a>

## 38 SYS_PORTLET 公共 Portlet 定义

来源：PDF 第 32–33 页。

```text
Description
可被用户订阅的Portlet，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getObjectId()
CATEGORYNAME NVARCHAR2(64) 分类
PORTLETTITLE NVARCHAR2(64) 门户标题
PORTLETHEIGHT NVARCHAR2(6) 门户高度
LINKURL NVARCHAR2(200) 功能URL地址
ICON16 NVARCHAR2(220) 小图片 一个URL资源，规格：16*16
ICON64 NVARCHAR2(220) 中图片 一个URL资源，规格：64*64
ICON96 NVARCHAR2(220) 大图片 一个URL资源，规格：96*96
APPID NVARCHAR2(64) 应用ID 只读
[续 PDF 第 33 页]
ISACTIVITY NUMBER(1) 是否启用 如果关闭或该应用被卸载，置为0
NOTIFIER NVARCHAR2(128) 气泡信息推送接口 一个接口实现类，被特定的风格支持
PORTLETCFG NVARCHAR2(128) 门户配置接口 一个接口实现类，提供给用户的选项
Index
索引名称 类型 字段
AWS_SYS_PORTLET_PK PK ID
```

<a id="table-sys_userportal"></a>

## 39 SYS_USERPORTAL 用户订阅的 Portlet

来源：PDF 第 33–34 页。

```text
Description
已被用户订阅的门户，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID NVARCHAR2(36) UUID标识，UUIDGener.getObjectId()
USERID NVARCHAR2(36) 用户帐户
PORTALID NVARCHAR2(36) 桌面ID 如子系统ID或自定义的不重复UUID
PORTLETID NVARCHAR2(36) 门户定义ID 如果该门户来自SYS_PORTLET
PORTLETTITLE NVARCHAR2(64) 门户标题
PORTLETHEIGHT NVARCHAR2(6) 门户高度
LINKURL NVARCHAR2(200) 功能URL地址
ORDERINDEX NUMBER(2) 显示顺序
POOLNAME NVARCHAR2(12) 布局容器名
PROFILEDATA NVARCHAR2(2000) 门户配置数据
Index
索引名称 类型 字段
AWS_USERPORTAL_PK PK ID
[续 PDF 第 34 页]
工具表
```

<a id="table-sys_iox"></a>

## 40 SYS_IOX 实例高级分类细项定义

来源：PDF 第 34 页。

```text
Description
存储流程实例和任务实例高级分类的细项定义，对应的名称在“实例高级分类管理”的
多语言包中配置。该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(36) 定义Id UUID标识
ADVANCETYPE NVARCHAR2(8) 高级分类的类型 四类：IOBD/IOR/IOS/IOC
ORDERINDEX NUMBER(3) 排序使用 ADVANCETYPE相同的一组ID，显示顺序
Index
索引名称 类型 字段
AWS_SYS_IOX_PK PK ID
```

<a id="table-sys_userprofile"></a>

## 41 SYS_USERPROFILE 用户扩展配置

来源：PDF 第 34–35 页。

```text
Description
这是一个开放给平台和上层应用的工具表，为账户存储自定义的配置信息。为保持JSON
格式和预防命名冲突，建议使用API读写DATA数据
Table
字段 类型 字段标题 注释
USERID NVARCHAR2(36) 账户名
PROFILEKEY NVARCHAR2(220) 配置项关键词 配置项大类
PROFILEVALUE NVARCHAR2(2000) 配置值 配置细项/值，一个自定义的JSON串
Index
[续 PDF 第 35 页]
索引名称 类型 字段
AWS_SYS_USER_PROFILE_PK PK USERID,PROFILEKEY
```

<a id="table-sys_function_access"></a>

## 42 SYS_FUNCTION_ACCESS 功能访问记录

来源：PDF 第 35 页。

```text
Description
记录访问者对主要功能的访问记录，为操作者提供友好的历史回顾
Table
字段 类型 字段标题 注释
ID CHAR(36) UUID标识
CATEGORYTYPE NUMBER(2) 分类编号 历史记录方案，如1=CONSOLE类操作
ACCESSUSER NVARCHAR2(36) 访问人(客体）
ACCESSTIME DATETIME 访问时间
RESOURCETYPE NUMBER(2) 资源分类（主体） 对应每类HSYSTEM的约定
RESOURCEID NVARCHAR2(36) 资源ID（主体实例） 如流程模型ID、表单模型ID
EXT1 NVARCHAR2(64) 扩展字段
EXT2 NVARCHAR2(128) 扩展字段
Index
索引名称 类型 字段
AWS_SYS_FUNCTION_ACCESS_PK PK ID
```

<a id="table-sys_sequence"></a>

## 43 SYS_SEQUENCE 系统序列值

来源：PDF 第 35–36 页。

```text
Description
存放平台和应用的序列值
Table
字段 类型 字段标题 注释
SEQUENCENAME NVARCHAR2(100) 序列名称
SEQUENCEVALUE NUMBER(16) 序列值
CACHESTEP NUMBER(10) 内存步长
Index
[续 PDF 第 36 页]
索引名称 类型 字段
AWS_SYS_SEQUENCE_PK PK SEQUENCENAME
```

<a id="table-sys_dw_user_profile"></a>

## 44 SYS_DW_USER_PROFILE 数据窗口用户配置

来源：PDF 第 37 页。

```text
Description
存放数据模型中用户自定义的列信息
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键 主键
VIEWID CHAR(36) 视图id
USERID NVARCHAR2(36) 用户uid
PROFILE_TYPE NUMBER(1) 类型 1为列锁，2为字段
PROFILE_VAL NVARCHAR2(36) 值 列锁时存数字，字段时存字段名称
WIDTH NVARCHAR2(10) 字段宽度
ISDISPLAY NUMBER(1) 是否显示
ORDERINDEX NUMBER(4) 顺序号
PAGE NUMBER(3)
Index
索引名称 类型 字段
SYS_DW_USER_PROFILE_PK PK ID
公共功能表
```

<a id="table-sys_patch"></a>

## 45 SYS_PATCH 版本补丁

来源：PDF 第 37–38 页。

```text
Description
Table
字段 类型 字段标题 注释
ID CHAR(36) 唯一标识 UUID标识，UUIDGener.getUUID()
DOWNLOADID CHAR(36) 下载请求的ID
[续 PDF 第 38 页]
VERSIONID NVARCHAR2(36) 最新版本号
OPSTATE NVARCHAR2(20) 操作状态 记录该版本的一个操作状态
 downloading 下载进行中
 downloaded 下载完成
 planning 该版本号已经加入计划安装
 upgrading 安装中
 upgraded 已安装，该版本号已经安装过
 deplanning 降级加入计划状态
 degraded 降级安装成功后的状态值
OPDATE DATE 操作时间
MD5DIGEST CHAR(32) MD5摘要
ISDEGRADE NUMBER(1) 是否可降级 1-可以降级，0-不能降级
RELEASETYPE NUMBER(1) 版本类型 1-正式版，2-预览版
Index
索引名称 类型 字段
```

<a id="table-sys_patch_bootstrap"></a>

## 46 SYS_PATCH_BOOTSTRAP 服务启动补丁

来源：PDF 第 38–39 页。

```text
Description
用于记录和控制当前AWS服务的程序自动升级包的安装和错误审计
Table
字段 类型 字段标题 注释
ID CHAR(36) 唯一标识 UUID标识，UUIDGener.getUUID()
CLASSNAME NVARCHAR2(250) 类名称
PATCHNAME NVARCHAR2(128) 补丁名
PATCHDESC NVARCHAR2(250) 补丁说明
PATCHDATE NVARCHAR2(32) 发布日期
BEGINTIME DATE 开始时间
ENDTIME DATE 完成时间
STATE NUMBER(1) 状态 0-正在执行
1-执行成功
2-执行出错，被忽略
[续 PDF 第 39 页]
3-执行错误，被终止
9-下次重新执行
ERRLOG NVARCHAR2(2000) 异常信息 如果状态为2、3，这里有异常
INSTNAME NVARCHAR2(90) AWS服务实例名称 AWS节点
Index
索引名称 类型 字段
日志表
```

<a id="table-sys_audit_log"></a>

## 47 SYS_AUDIT_LOG 用户操作日志

来源：PDF 第 39–40 页。

```text
Description
存放BPM系统中用户的操作日志
Table
字段 类型 字段标题 注释
ID CHAR(36)
LOG_CHANNEL NVARCHAR2(32) 审计目标大类 例如：建模类，安全类，集成类
LOG_CATALOG NVARCHAR2(64) 审计目标小类 菜单。例如：运行，建模，集成
LOG_OBJECT NVARCHAR2(120) 审计目标 操作的系统功能点。例如：一个人员的ID
OP NVARCHAR2(64) 操作 动作，例如新建/删除
OP_TIME DATE 操作时间
OP_IP NVARCHAR2(225) 操作IP
OP_INFO NVARCHAR2(512) 备注信息 备注信息。格式自定义，可以存json等
OP_LEVEL NUMBER(1) 日志级别 INFO/WARN/ERR：5/7/9
AUDIT_ROLE NUMBER(1) 审计角色 日志由谁审计：系统管理员/安全保密员/安
全审计员：1/2/3
OP_USER NVARCHAR2(64) 操作用户 操作用户。可能是人也可能是外部系统，当
操作者很明确时可省略，例如定时器执行行
[续 PDF 第 40 页]
为
EXT1 NVARCHAR2(64) 扩展字段
Index
索引名称 类型 字段
AWS_AUDIT_LOG_PK PK ID
```

<a id="table-sys_session"></a>

## 48 SYS_SESSION Session 表

来源：PDF 第 40–41 页。

```text
Description
存放BPM系统用户会话，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
SESSIONID CHAR(36) 会话值 sid
ISSDK NUMBER(1) 会话创建方式 0：用户，1：程序
USERID NVARCHAR2(36) 账户名
IP NVARCHAR2(128) IP地址 支持IPv4和IPv6
STARTTIME NUMBER(16) 创建时间 (毫秒)
REFRESHTIME NUMBER(16) 最近一次刷新时间 (毫秒)
CLOSETIME NUMBER(16) 关闭时间 (毫秒)
DEVICETYPE NVARCHAR2(16) 登录设备类型
DEVICELANG NVARCHAR2(16) 登录设备语言
SESSIONSCOPE CHAR(1) 会话有效范围 A：控制台，P：门户客户端，C：CoE
当处于集群部署时，如果该值为空表示由
Web层的算法指定该Session请求的AWS
INSTNAME NVARCHAR2(90) AWS服务实例名称
目标节点;如果该值指定一个AWS实例名，
则Web层请求总是指向该AWS节点
CLOSED NUMBER(1) 是否关闭 0：否，1：是
Index
索引名称 类型 字段
AWS_SYS_SESSION_PK PK SESSIONID
AWS_SYS_SESSION_IND1 Index CLOSED
AWS_SYS_SESSION_IND2 Index USERID
[续 PDF 第 41 页]
定时器
```

<a id="table-jobc_job_details"></a>

## 49 JOBC_JOB_DETAILS

来源：PDF 第 41 页。

```text
Description
Table
字段 类型 字段标题 注释
JOB_NAME VARCHAR2(200)
JOB_GROUP VARCHAR2(200)
DESCRIPTION VARCHAR2(250)
JOB_CLASS_NAME VARCHAR2(250)
IS_DURABLE VARCHAR2(1)
IS_VOLATILE VARCHAR2(1)
IS_STATEFUL VARCHAR2(1)
REQUESTS_RECOVERY VARCHAR2(1)
JOB_DATA BLOB
Index
索引名称 类型 字段
SYS_C0027850 PK JOB_NAME,JOB_GROUP
IDX_JOBC_J_REQ_RECOVERY Index REQUESTS_RECOVERY
```

<a id="table-jobc_job_listeners"></a>

## 50 JOBC_JOB_LISTENERS

来源：PDF 第 41–42 页。

```text
Description
Table
字段 类型 字段标题 注释
[续 PDF 第 42 页]
JOB_NAME VARCHAR2(200)
JOB_GROUP VARCHAR2(200)
JOB_LISTENER VARCHAR2(200)
Index
索引名称 类型 字段
SYS_C0027854 PK JOB_NAME,JOB_GROUP,JOB_LISTENER
SYS_C0027855 Foreign JOB_NAME,JOB_GROUP
```

<a id="table-jobc_triggers"></a>

## 51 JOBC_TRIGGERS

来源：PDF 第 42–43 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
JOB_NAME VARCHAR2(200)
JOB_GROUP VARCHAR2(200)
IS_VOLATILE VARCHAR2(1)
DESCRIPTION VARCHAR2(250)
NEXT_FIRE_TIME NUMBER(13)
PREV_FIRE_TIME NUMBER(13)
PRIORITY NUMBER(13)
TRIGGER_STATE VARCHAR2(16)
TRIGGER_TYPE VARCHAR2(8)
START_TIME NUMBER(13)
END_TIME NUMBER(13)
CALENDAR_NAME VARCHAR2(200)
MISFIRE_INSTR NUMBER(2)
JOB_DATA BLOB
Index
索引名称 类型 字段
[续 PDF 第 43 页]
SYS_C0027864 PK TRIGGER_NAME,TRIGGER_GROUP
SYS_C0027865 Foreign JOB_NAME,JOB_GROUP
IDX_JOBC_T_NEXT_FIRE_TIME Index NEXT_FIRE_TIME
IDX_JOBC_T_STATE Index TRIGGER_STATE
IDX_JOBC_T_NFT_ST Index NEXT_FIRE_TIME,TRIGGER_STATE
IDX_JOBC_T_VOLATILE Index IS_VOLATILE
```

<a id="table-jobc_simple_triggers"></a>

## 52 JOBC_SIMPLE_TRIGGERS

来源：PDF 第 43 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
REPEAT_COUNT NUMBER(7)
REPEAT_INTERVAL NUMBER(12)
TIMES_TRIGGERED NUMBER(10)
Index
索引名称 类型 字段
SYS_C0027871 PK TRIGGER_NAME,TRIGGER_GROUP
SYS_C0027872 Foreign TRIGGER_NAME,TRIGGER_GROUP
```

<a id="table-jobc_cron_triggers"></a>

## 53 JOBC_CRON_TRIGGERS

来源：PDF 第 43–44 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
CRON_EXPRESSION VARCHAR2(120)
[续 PDF 第 44 页]
TIME_ZONE_ID VARCHAR2(80)
Index
索引名称 类型 字段
SYS_C0027876 PK TRIGGER_NAME,TRIGGER_GROUP
SYS_C0027877 Foreign TRIGGER_NAME,TRIGGER_GROUP
```

<a id="table-jobc_blob_triggers"></a>

## 54 JOBC_BLOB_TRIGGERS

来源：PDF 第 44 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
BLOB_DATA BLOB
Index
索引名称 类型 字段
SYS_C0027880 PK TRIGGER_NAME,TRIGGER_GROUP
SYS_C0027881 Foreign TRIGGER_NAME,TRIGGER_GROUP
```

<a id="table-jobc_trigger_listeners"></a>

## 55 JOBC_TRIGGER_LISTENERS

来源：PDF 第 44–45 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
TRIGGER_LISTENER VARCHAR2(200)
Index
[续 PDF 第 45 页]
索引名称 类型 字段
SYS_C0027885 PK TRIGGER_NAME,TRIGGER_GROUP,TRIGGER_LISTE
NER
SYS_C0027886 Foreign TRIGGER_NAME,TRIGGER_GROUP
```

<a id="table-jobc_calendars"></a>

## 56 JOBC_CALENDARS

来源：PDF 第 45 页。

```text
Description
Table
字段 类型 字段标题 注释
CALENDAR_NAME VARCHAR2(200)
CALENDAR BLOB
Index
索引名称 类型 字段
SYS_C0027889 PK CALENDAR_NAME
```

<a id="table-jobc_paused_trigger_grps"></a>

## 57 JOBC_PAUSED_TRIGGER_GRPS

来源：PDF 第 45 页。

```text
Description
Table
字段 类型 字段标题 注释
TRIGGER_GROUP VARCHAR2(200)
Index
索引名称 类型 字段
SYS_C0027891 PK TRIGGER_GROUP
```

<a id="table-jobc_fired_triggers"></a>

## 58 JOBC_FIRED_TRIGGERS

来源：PDF 第 46 页。

```text
Description
Table
字段 类型 字段标题 注释
ENTRY_ID VARCHAR2(95)
TRIGGER_NAME VARCHAR2(200)
TRIGGER_GROUP VARCHAR2(200)
IS_VOLATILE VARCHAR2(1)
INSTANCE_NAME VARCHAR2(200)
FIRED_TIME NUMBER(13)
PRIORITY NUMBER(13)
STATE VARCHAR2(16)
JOB_NAME VARCHAR2(200)
JOB_GROUP VARCHAR2(200)
IS_STATEFUL VARCHAR2(1)
REQUESTS_RECOVERY VARCHAR2(1)
Index
索引名称 类型 字段
SYS_C0027900 PK ENTRY_ID
IDX_JOBC_FT_TRIG_NAME Index TRIGGER_NAME
IDX_JOBC_FT_TRIG_GROUP Index TRIGGER_GROUP
IDX_JOBC_FT_TRIG_NM_GP Index TRIGGER_NAME,TRIGGER_GROUP
IDX_JOBC_FT_TRIG_VOLATILE Index IS_VOLATILE
IDX_JOBC_FT_TRIG_INST_NAME Index INSTANCE_NAME
IDX_JOBC_FT_JOB_NAME Index JOB_NAME
IDX_JOBC_FT_JOB_GROUP Index JOB_GROUP
IDX_JOBC_FT_JOB_STATEFUL Index IS_STATEFUL
IDX_JOBC_FT_JOB_REQ_RECOVERY Index REQUESTS_RECOVERY
```

<a id="table-jobc_scheduler_state"></a>

## 59 JOBC_SCHEDULER_STATE

来源：PDF 第 47 页。

```text
Description
Table
字段 类型 字段标题 注释
INSTANCE_NAME VARCHAR2(200)
LAST_CHECKIN_TIME NUMBER(13)
CHECKIN_INTERVAL NUMBER(13)
Index
索引名称 类型 字段
SYS_C0027904 PK INSTANCE_NAME
```

<a id="table-jobc_locks"></a>

## 60 JOBC_LOCKS

来源：PDF 第 47 页。

```text
Description
Table
字段 类型 字段标题 注释
LOCK_NAME VARCHAR2(40)
Index
索引名称 类型 字段
SYS_C0027906 PK LOCK_NAME
CC
```

<a id="table-sys_cc_ws"></a>

## 61 SYS_CC_WS XBus 发布成服务

来源：PDF 第 48 页。

```text
Description
Table
字段 类型 字段标题 注释
Index
索引名称 类型 字段
```

<a id="table-ws_profile"></a>

## 62 WS_PROFILE webserviceUUID 策略表

来源：PDF 第 48–49 页。

```text
Description
Table
字段 类型 字段标题 注释
Index
索引名称 类型 字段
[续 PDF 第 49 页]
SLA
```

<a id="table-sys_sla_dim_m"></a>

## 63 SYS_SLA_DIM_M SLA 指标分钟维度数据

来源：PDF 第 49 页。

```text
Description
以5分钟为单位，存储每个AWS服务节点的SLA指标值。
Table
字段 类型 字段标题 注释
ID CHAR(36) 定义Id UUID标识
INSTNAME NVARCHAR2(90) AWS服务实例名称
METRICID NVARCHAR2(50) 指标Id 格式：resourceName.metricName
VAVG NUMERIC(17,4) 平均值 百分比的值以小数存储，以下也是
VMAX NUMERIC(17,4) 最大值
VMIN NUMERIC(17,4) 最小值
VCOUNT NUMERIC(10) 数据量 采集数据的数量
VTIME CHAR(12) 采集时间 格式：年月日时分，如201410132005
固定每隔5分钟一条记录。可能因为停机等
原因，288条记录可能是不连续的，但分钟
一定是5的倍数
ISPROCESSING NUMERIC(1) 是否处理成小时 0-未处理；1-已处理
Index
索引名称 类型 字段
AWS_SYS_SLA_DIM_M_PK PK ID
AWS_SYS_SLA_DIM_M_UK1 Union INSTNAME,METRICID,VTIME
```

<a id="table-sys_sla_dim_h"></a>

## 64 SYS_SLA_DIM_H SLA 指标小时维度数据

来源：PDF 第 49–50 页。

```text
Description
以1小时为单位，存储每个AWS服务节点的SLA指标值。
Table
[续 PDF 第 50 页]
字段 类型 字段标题 注释
ID CHAR(36) 定义Id UUID标识
INSTNAME NVARCHAR2(90) AWS服务实例名称
METRICID NVARCHAR2(50) 指标Id 格式：resourceName.metricName
VAVG NUMERIC(17,4) 平均值 百分比的值以小数存储，以下也是
VMAX NUMERIC(17,4) 最大值
VMIN NUMERIC(17,4) 最小值
VCOUNT NUMERIC(10) 数据量 收集到该指标的数量
VTIME CHAR(10) 采集时间 格式：年月日时分，如2014101320
固定每隔1小时一条记录。可能因为停机等
原因，360条记录可能是不连续的
ISPROCESSING NUMERIC(1) 是否处理成天 0-未处理；1-已处理
Index
索引名称 类型 字段
AWS_SYS_SLA_DIM_H_PK PK ID
AWS_SYS_SLA_DIM_H_UK1 Union INSTNAME,METRICID,VTIME
```

<a id="table-sys_sla_dim_d"></a>

## 65 SYS_SLA_DIM_D SLA 指标天维度数据

来源：PDF 第 50–51 页。

```text
Description
以1天为单位，存储每个AWS服务节点的SLA指标值。
Table
字段 类型 字段标题 注释
ID CHAR(36) 定义Id UUID标识
INSTNAME NVARCHAR2(90) AWS服务实例名称
METRICID NVARCHAR2(50) 指标Id 格式：resourceName.metricName
VAVG NUMERIC(17,4) 平均值 百分比的值以小数存储，以下也是
VMAX NUMERIC(17,4) 最大值
VMIN NUMERIC(17,4) 最小值
VCOUNT NUMERIC(10) 数据量 收集到该指标的数量
VTIME CHAR(8) 采集时间 格式：年月日时分，如20141013
固定每隔1天一条记录。可能因为停机等原
因，365条记录可能是不连续的
[续 PDF 第 51 页]
ISPROCESSING NUMERIC(1) 是否处理成年 0-未处理；1-已处理【规划，未使用】
Index
索引名称 类型 字段
AWS_SYS_SLA_DIM_D_PK PK ID
AWS_SYS_SLA_DIM_D_UK1 Union INSTNAME,METRICID,VTIME
```

<a id="table-sys_sla_alarm"></a>

## 66 SYS_SLA_ALARM SLA 告警记录

来源：PDF 第 51 页。

```text
Description
存储每个AWS服务节点的SLA告警记录。
Table
字段 类型 字段标题 注释
ID CHAR(36) 告警事件Id UUID标识
INSTNAME NVARCHAR2(90) AWS服务实例名称
ALARMNAME NVARCHAR2(50) 告警名称
EVENTTIME DATETIME 告警时间
ALARMLEVEL NUMERIC(1) 告警级别 0-info;1-warn;2-err
METRICID NVARCHAR2(50) 指标Id 格式：resourceName.metricName
TAKEVALUE NUMERIC(17,4) 取值 实际值
TAKEDETAIL NVARCHAR2(2000) 详细信息
APPID NVARCHAR2(64) 应用Id 可选补充
RESOURCEID NVARCHAR2(64) 资源对象Id 可选补充
ISREAD NUMERIC(1) 是否标记已读 0-未读；1-已读
Index
索引名称 类型 字段
AWS_SYS_SLA_ALARM_PK PK ID
AWS_SYS_SLA_ALARM_IND1 Index INSTNAME
CoE 系统表
```

<a id="table-sys_coe_property"></a>

## 67 SYS_COE_PROPERTY 属性字典表

来源：PDF 第 52 页。

```text
Description
存储键值对关系的数据，程序会缓存此类数据，根据KEY快速的获得相应VALUE。
Table
字段 类型 字段标题 注释
PROPERTYKEY NVARCHAR2(128) 键 属性字典键
PROPERTYVALUE NVARCHAR2(2000) 值 属性字典值
Index
索引名称 类型 字段
AWS_SYS_COE_PROPERTY_PK PK PROPERTY_KEY
```

<a id="table-sys_coe_user"></a>

## 68 SYS_COE_USER COE 平台用户表

来源：PDF 第 52 页。

```text
Description
用于存储登录COE平台的高级用户相关信息和权限。
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引
USERID NVARCHAR2(36) 登录账户
ISADMIN NUMBER(1) 是否系统管理员 可以访问CoE系统管理模块
Index
索引名称 类型 字段
AWS_SYS_COE_USER_PK PK ID
```

<a id="table-sys_coe_pal_workspace"></a>

## 69 SYS_COE_PAL_WORKSPACE 流程资产库定义

来源：PDF 第 52–53 页。

```text
Description
存储流程资产数据，该数据不被缓存。
Table
[续 PDF 第 53 页]
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引
WSNAME NVARCHAR2(255) 资产库名称
WSDM NVARCHAR2(255) 流程办公室成员
WSADMIN NVARCHAR2(255) 管理员 可以从CoE控制台访问该资产库全部功能
WSDESC NVARCHAR2(255) 描述
WSSTATE NUMBER(1) 状态
WSORGTYPE NUMBER(1) 资产范围 业务域，集团...
WSTCTYPE NUMBER(1) 顶层分类原则
WSBGURL NVARCHAR2(255) 背景图路径
WSORDERINDEX NUMBER(3) 排序使用
WSVER NUMBER(3) 当前版本号
WSVERSIONUUID CHAR(36) 资产库版本ID 多个版本的资产库WS_VERSION_ID一样
ISUSE NUMBER(1) 是否是默认使用
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_WORKSPACE_PK PK ID
```

<a id="table-sys_coe_pal_repository"></a>

## 70 SYS_COE_PAL_REPOSITORY 流程资产仓库内容

来源：PDF 第 53–54 页。

```text
Description
存储资产库里每个文件的内容，该数据不被缓存。
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引
WSID CHAR(36) 资产库ID
PLRID CHAR(36) 版本改动标识
PLNO NVARCHAR2(36) 编号
PLNAME NVARCHAR2(128) 名称
PLLEVEL NUMBER(1) 第几级
PLPARENTID NVARCHAR2(36) 父级节点ID
PLORDERINDEX NUMBER(3) 当前层级显示顺序
[续 PDF 第 54 页]
PLISBOTTOMLEVEL NUMBER(1) 层次 高层/低层
PLDESC NVARCHAR2(2000) 描述
PLRD NVARCHAR2(36) 责任部门
PLRP NVARCHAR2(36) 责任人
PM NVARCHAR2(36) 里程碑
PLINPUT NVARCHAR2(255) 输入
PLOUTPUT NVARCHAR2(255) 输出
PLEXECTYPE NUMBER(1) 执行方式
PLSYSTEMNAME NVARCHAR2(36) 系统名称 引用一个ID
PLAWSPID CHAR(36) 流程模型ID 挂接AWS的一个流程
PLDIAGRAMURL NVARCHAR2(255) 图片地址
PLCOLOR NVARCHAR2(36) 颜色标记
PLCATEGORY NVARCHAR2(36) 建模方法大类
PLMETHODID NVARCHAR2(36) 建模方法
PLVER NUMBER(3) 版本号 文件版本号
PLVERSIONID CHAR(36) 库内容版本ID 多个版本的库内容PL_VERSION_ID一样
ISUSE NUMBER(1) 是否是设计版本 多版本，有且只有一个
ISPUBLISH NUMBER(1) 是否是发布版本 多版本，有或没有，且只有一个
ISSYSTEMFILE NUMBER(1) 是否系统文件 如二分法创建的根文件不能删除
FILEPATH NVARCHAR2(255 文件路径
)
HISTORYMAXVERSION NUMBER(6) 历史版本号
VIEWCOUNT NUMBER(12) 浏览次数 发布至门户后，文件被点击浏览的次数
CREATEUSER VARCHAR(36) 创建人
MODIFYUSER VARCHAR(36) 最后修改人
CREATEDATE DATETIME 创建时间
MODIFYDATE DATETIME 最后修改时间
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_REPOSITORY_PK PK ID
```

<a id="table-sys_coe_pal_shape_copy"></a>

## 71 SYS_COE_PAL_SHAPE_COPY 形状复制副本表

来源：PDF 第 54–55 页。

```text
Description
[续 PDF 第 55 页]
存储形状复制的信息表。
Table
字段 类型 字段标题 注释
ID NVARCHAR2(64) 主键唯一索引
SHAPEGROUPID NVARCHAR2(64) 组分类的id
SHAPENAME NVARCHAR2(128) 形状名称
SHAPECATEGORYNAME NVARCHAR2(64) 形状分类
PALREPOSITORYID CHAR(36) 资产库流程文件id
ISDELETE CHAR(1) 是否删除
SHAPETYPE NVARCHAR2(36) 形状类型
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_SHAPE_COPY_PK PK ID
```

<a id="table-sys_coe_pal_shape_paste"></a>

## 72 SYS_COE_PAL_SHAPE_PASTE 形状粘贴副本表

来源：PDF 第 55 页。

```text
Description
存储形状粘贴时的信息表。
Table
字段 类型 字段标题 注释
ID NVARCHAR2(64) 主键唯一索引
SHAPEGROUPID NVARCHAR2(64) 组分类
SHAPENAME NVARCHAR2(128) 形状名称
SHAPECATEGORYNAME NVARCHAR2(64) 形状分类
PALREPOSITORYID CHAR(36) 文件id
ISDELETE CHAR(1) 是否删除
SHAPETYPE NVARCHAR2(36) 形状类型
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_SHAPE_PASTE_PK PK ID
```

<a id="table-sys_coe_pal_shape_relation"></a>

## 73 SYS_COE_PAL_SHAPE_RELATION 形状关联表

来源：PDF 第 56 页。

```text
Description
存储形状关联关系表。
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引
SHAPENAME NVARCHAR2(128) 形状名称
SHAPERELATIONID NVARCHAR2(64) 关联ID
SHAPEID NVARCHAR2(64) 形状ID
PALREPOSITORYID CHAR(36) 文件ID
FILENAME NVARCHAR2(128) 文件名称
SHAPETEXT NVARCHAR2(128) 形状内容
SHAPECATEGORY NVARCHAR2(128) 形状所属类型
SHAPEPID NVARCHAR2(64) 形状父id
SHAPEPLNAME NVARCHAR2(128) 形状所在文件名称
SHAPEGROUPID NVARCHAR2(64) 形状组id
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_SHAPE_RT_PK PK ID
```

<a id="table-sys_coe_pal_upfile"></a>

## 74 SYS_COE_PAL_UPFILE 附件表

来源：PDF 第 56–57 页。

```text
Description
存储附件表。
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键唯一索引
PALREPOSITORYID CHAR(36) 文件ID
SHAPEID NVARCHAR2(64) 形状ID
FILETYPE CHAR(1) 附件场景类型 F-文件；S-形状
FILENAME NVARCHAR2(128) 附件名称
[续 PDF 第 57 页]
DOWNLOAD NUMBER(1)
CREATEUSER NVARCHAR2(36)
CREATETIME DATE
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_UPFILE_PK PK UUID
```

<a id="table-sys_coe_pal_shape_file"></a>

## 75 SYS_COE_PAL_SHAPE_FILE 形状与文件表

来源：PDF 第 57 页。

```text
Description
存储开关与文件的关系
Table
字段 类型 字段标题 注释
ID NVARCHAR2(64) 形状id UUID标识，UUIDGener.getUUID()
PALREPOSITORYID CHAR2(36) 文件id
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_SHAPE_FILE_PK PK ID
```

<a id="table-sys_coe_pal_systemname"></a>

## 76 SYS_COE_PAL_SYSTEMNAME 系统表

来源：PDF 第 57–58 页。

```text
Description
存储开关与文件的关系
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键 UUID标识，UUIDGener.getUUID()
SYSTEMNAME NVARCHAR2(36) 系统名称
ISDEFAULT NUMBER(1) 是否默认
Index
索引名称 类型 字段
[续 PDF 第 58 页]
AWS_SYS_COE_PAL_SYSTEMNAME_PK PK ID
```

<a id="table-sys_coe_team_perm"></a>

## 77 SYS_COE_TEAM_PERM

来源：PDF 第 58 页。

```text
Description
存放小组可访问的资源，例如PAL文件资源的权限。该表被缓存管理，AWSBPM服务
启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
TEAMID CHAR(36) 小组ID
WSID CHAR(36) 资产库ID
PERMTYPE NUMBER(2) 权限类型 1-访问资产库文件权限
RESOURCEID NVARCHAR2(128) 资源ID 如果是1，存放PALREPOSITORYID(版本ID)
Index
索引名称 类型 字段
AWS_SYS_COE_TEAM_PERM_PK PK ID
AWS_SYS_COE_TEAM_PERM_UK1 UK TEAMID,WSID,PERMTYPE,RESOURCEID
```

<a id="table-sys_coe_teammember_perm"></a>

## 78 SYS_COE_TEAMMEMBER_PERM

来源：PDF 第 58–59 页。

```text
Description
存放小组成员操作权限，例如对该小组内PAL文件的操作权限。该表被缓存管理，AWS
BPM服务启动后不允直接开库操作，CoE向外部App提供SDKAPI封装，自身不提供维护
界面
Table
字段 类型 字段标题 注释
ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
TEAMID CHAR(36) 小组ID
USERID NVARCHAR2(36) 用户ID
ACTIONTYPE NVARCHAR2(64) 操作权限 w,d,v,p,apps,写、删、版本、发布、访问扩
展应用
[续 PDF 第 59 页]
Index
索引名称 类型 字段
SYS_COE_TEAMMEMBER_PERM_PK PK ID
SYS_COE_TEAMMEMBER_PERM_UK1 UK TEAMID,USERID
```

<a id="table-sys_coe_pal_usergroup"></a>

## 79 SYS_COE_PAL_USERGROUP

来源：PDF 第 59 页。

```text
Description
定义访问流程发布门户的普通用户小组，该表被缓存管理，AWSBPM服务启动后不允直接
开库操作
Table
序号 字段 类型 字段标题 注释
1. ID char(36) 主键 UUID标识，UUIDGener.getObjectId()
2. WSID CHAR(36) 资产库ID
3. GROUPCODE NVARCHAR2(36) 代码 资产库中唯一，默认一个UUID可修改
4. CATEGORY NVARCHAR2(64) 分类
5. GROUPNAME NVARCHAR2(128) 名称
6. GROUPDESC NVARCHAR2(255) 说明
7. CREATEUSER NVARCHAR2(36) 创建者
8. CREATEDATE DATETIME 创建时间
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_USERGROUP_PK PK ID
AWS_SYS_COE_PAL_USERGROUP_UK1 UK WSID,GROUPCODE
```

<a id="table-sys_coe_pal_usergroup_perm"></a>

## 80 SYS_COE_PAL_USERGROUP_PERM

来源：PDF 第 59–60 页。

```text
Description
[续 PDF 第 60 页]
小组可访问的PAL资源权限，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
序号 字段 类型 字段标题 注释
1. ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
2. GROUPID CHAR(36) 用户组ID
3. PERMTYPE NUMBER(2) 权限类型 1-浏览资产库文件权限
4. RESOURCEID NVARCHAR2(128) 资源ID 如果是1，存放PALREPOSITORYID(版
本ID)
Index
索引名称 类型 字段
SYS_COE_PAL_USERGROUP_PERM_PK PK ID
SYS_COE_PAL_USERGROUP_PERM_UK1 UK GROUPID,PERMTYPE,RESOURCEID
```

<a id="table-sys_coe_pal_usergroup_role"></a>

## 81 SYS_COE_PAL_USERGROUP_ROLE

来源：PDF 第 60–61 页。

```text
Description
存放用户组关联的AWS平台角色，该表被缓存管理，AWSBPM服务启动后不允直接开库
操作
Table
序号 字段 类型 字段标题 注释
1. ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
2. GROUPID CHAR(36) 用户组ID
3. ROLEID NVARCHAR2(36) 角色ID AWS平台的角色ID
Index
索引名称 类型 字段
SYS_COE_PAL_USERGROUP_ROLE_PK PK ID
[续 PDF 第 61 页]
SYS_COE_PAL_USERGROUP_ROLE_UK1 UK GROUPID,ROLEID
```

<a id="table-sys_coe_pal_comment"></a>

## 82 SYS_COE_PAL_COMMENT

来源：PDF 第 61 页。

```text
Description
存放对资产库文件的讨论。如果启用工作网络，双向同步
Table
序号 字段 类型 字段标题 注释
1. ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
2. PID CHAR(36) 父贴ID
3. STREAMID CHAR(36) 信息流ID 如果启用了工作网络，该评论双向同步
至工作网络的信息流Id
4. WSID CHAR(36) 资产库ID 不是版本Id
5. TARGETTYPE NUMBER(1) 评论对象类型 0-资产库文件
6. TARGETID CHAR(36) 评论对象ID 如果是资产库文件，不是版本Id
7. TEAMID CHAR(36) 小组ID 如果评论来自工作网络小组，允许为空
8. USERID NVARCHAR2(36) 留言人
9. USERCOMMENT NVARCHAR2(1000) 留言
10. COMMENTDATE DATETIME 留言时间
11. INFOTYPE NUMBER(1) 信息类型 0-来自内部讨论，发布门户不可见
1-来自发布门户或与之互动，均可见
Index
索引名称 类型 字段
SYS_COE_PAL_COMMENT_PK PK ID
SYS_COE_PAL_COMMENT_IND1 Index TARGETID,COMMENTDATE
```

<a id="table-sys_coe_pal_publish"></a>

## 83 SYS_COE_PAL_PUBLISH

来源：PDF 第 62 页。

```text
Description
流程发布历史表，该数据被外部流程审核完毕后通过API写入，并更新资产库文件发布版
本
Table
序号 字段 类型 字段标题 注释
1. ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
2. PROCESSINSTID NVARCHAR2(36) 流程实例Id 外部流程实例Id
3. WSID CHAR(36) 资产库ID 不是版本Id
4. USERID NVARCHAR2(36) 申请人
5. AUDITORID NVARCHAR2(36) 最终批准人 申请人和批准人不允许相同
6. PUBLISHDATE DATETIME 发布日期
7. PUBLISHDESC NVARCHAR2(1000) 发布说明
8. PUBLISHN NUMBER(6) 新发布文件
9. PUBLISHC NUMBER(6) 变更文件
10. PUBLISHS NUMBER(6) 停用文件
11 TEAMID CHAR(36) 小组Id 可选，如果发布申请来自小组
Index
索引名称 类型 字段
SYS_COE_PAL_PUBLISH_PK PK ID
SYS_COE_PAL_PUBLISH_IND1 Index PUBLISHDATE
```

<a id="table-sys_coe_pal_publish_list"></a>

## 84 SYS_COE_PAL_PUBLISH_LIST

来源：PDF 第 62–63 页。

```text
Description
流程发布历史清单表，该数据被外部流程审核完毕后通过API写入，并更新资产库文件发
布版本
[续 PDF 第 63 页]
Table
序号 字段 类型 字段标题 注释
1. ID CHAR(36) 主键 UUID标识，UUIDGener.getObjectId()
2. PID CHAR(36) 发布历史Id
3. PALREPOSITORYID CHAR(36) 资产库文件ID 不是版本Id
4. ACTIONTYPE CHAR(1) 发布类型 N-新发布；C-变更；S-停用
5. PUBLISHDESC NVARCHAR2(255) 发布说明
Index
索引名称 类型 字段
SYS_COE_PAL_PUBLISH_LIST_PK PK ID
SYS_COE_PAL_PUBLISH_LIST_IND1 Index PID
```

<a id="table-sys_coe_pal_output_task"></a>

## 85 SYS_COE_PAL_OUTPUT_TASK

来源：PDF 第 63–65 页。

```text
Description
由报告生成器生成文档输出任务
Table
序号 字段 类型 字段标题 注释
1. ID char(36) 主键 UUID标识，UUIDGener.getObjectId()
2. TEAMID CHAR(36) 小组ID 可以为空
3. WSID CHAR(36) 资产库ID
4. PROFILEID NVARCHAR(36) App的配置Id 报告生成器App的配置Id
5. TASKNAME NVARCHAR(64) 任务名称
6. USERID NVARCHAR(36) 创建人账户
7. CREATETIME DATETIME 创建时间
8. BEGINTIME DATETIME 开始时间
9. ENDTIME DATETIME 结束时间
10. TASKSTATE NUMBER(1) 任务状态 0-就绪
[续 PDF 第 64 页]
1-正在执行
2-成功
3-出错
11. THREADID NVARCHAR(128) 线程Id 处理该任务的线程标识，格式：
线程Id:AWS节点名
12. LANG NVARCHAR(32) 报告语言 生成报告的语言选项
Index
索引名称 类型 字段
AWS_SYS_COE_PAL_OUTPUT_TASK_PK PK ID
[续 PDF 第 65 页]
MDM 表
```

<a id="table-mdm_device"></a>

## 86 MDM_DEVICE 设备

来源：PDF 第 65 页。

```text
Description
已注册设备信息，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(40) MD5的串
DEVICEMODEL NVARCHAR2(32) 型号
DEVICEBRAND NVARCHAR2(32) 品牌
OSTYPE NUMBER(1) 操作系统类型 1-苹果、2-安卓
OSNAME NVARCHAR2(16) 操作系统 设备实际提供的名称
DEVICETYPE NUMBER(1) 设备类型 1-手机、2-平板
DEVICESTATUS NUMBER(1) 设备状态 1-启用、0-禁用
SECURITYSTATUS NUMBER(1) 安全状态 1-合规、2-不合规
ROOTED NUMBER(1) 是否已越狱/Root 0-未越狱， 1-已越狱，默认值为0
PHONENUMBER NVARCHAR2(16) 手机号
REGISTERTIME DATETIME 注册时间
REGISTERUSERID NVARCHAR2(36) 注册人
ASSETTYPE NUMBER(1) 所有者 公司或个人
USERID NVARCHAR2(36) 使用者
LASTLOGINTIME DATETIME 上次接入时间
UNREGISTERED NUMBER(1) 是否已注销 0-未注销， 1-已注销
Index
索引名称 类型 字段
AWS_MDM_DEVICE_PK PK ID
```

<a id="table-mdm_warning"></a>

## 87 MDM_WARNING 警告

来源：PDF 第 66 页。

```text
Description
设备警告信息
Table
字段 类型 字段标题 注释
ID CHAR(36) UUID标识，UUIDGener.getUUID()
DEVICEID CHAR(40) 设备ID MD5的串
WARNTIME DATETIME 警告时间
WARNTYPE NUMBER(2) 警告类型 0-策略违规、1-异常登录
WARNMSG NVARCHAR2(225) 警告信息 策略违规时保存违规信息
异常登录时保存用户登录id
HANDLED NUMBER(2) 是否已处理 0-未处理，1禁用、2启用、3锁屏、4数据
擦除、5删除设备
Index
索引名称 类型 字段
AWS_MDM_WARNING_PK PK ID
```

<a id="table-mdm_handlelog"></a>

## 88 MDM_HANDLELOG 设备处理日志

来源：PDF 第 66–67 页。

```text
Description
设备处理日志
Table
字段 类型 字段标题 注释
ID CHAR(36)
DEVICEID CHAR(40) 设备ID MD5的串
USERID NVARCHAR2(36) 处理人
HANDLETIME DATETIME 处理时间
HANDLETYPE NUMBER(2) 操作类型 禁用1、启用2、锁屏3、数据擦除4、删除
设备5、设备合规6、所有者变更为公司7、
所有者变更为个人8、使用者变更9
[续 PDF 第 67 页]
COMMANDID CHAR(36) 命令ID 锁屏、数据擦除、安装策略配置、删除应用
会发送远程命令，此处记录命令ID
Index
索引名称 类型 字段
AWS_MDM_HANDLELOG_PK PK ID
```

<a id="table-mdm_ios_authenticate"></a>

## 89 MDM_IOS_AUTHENTICATE iOS 设备认证表

来源：PDF 第 67 页。

```text
Description
iOS设备认证表
Table
字段 类型 字段标题 注释
ID CHAR(40) iOS 设 备 真 正 的 UDID ， iOS 设 备
authenticate请求时提供
DEVICEID CHAR(40) 设备ID 外键，对应MDM_DEVICE中的ID字段
TOPIC NVARCHAR2(100) Topic iOSMDM协议中的 topic
AUTHTIME DATETIME 设备认证时间 设备认证时间
PUSHMAGIC NVARCHAR2(100) PushMagic iOSMDM协议中的 PushMagic
TOKEN NVARCHAR2(100) Token iOSMDM协议中的 token
UNLOCKTOKEN BLOB UnLockToken iOSMDM协议中的 UnLockToken
Index
索引名称 类型 字段
AWS_MDM_IOS_AUTHENTICATE_PK PK ID
```

<a id="table-mdm_ios_command"></a>

## 90 MDM_IOS_COMMAND iOS 命令表

来源：PDF 第 67–68 页。

```text
Description
用来记录向设备发送出的请求命令，当命令通过苹果验证后设备会向iOSMDMServer
发送空闲请求，此时可从命令表中查询未执行的命令，返回给设备执行。
Table
[续 PDF 第 68 页]
字段 类型 字段标题 注释
ID CHAR(36)
COMMAND NVARCHAR2(72) 命令
DEVICEUDID CHAR(40) 设备UDID 外键， 对应 设备认证表中的ID字段
STATUS NUMBER(2) 命令状态 0为未发送， 1为已发送， 2为已执行
UPDATETIME DATETIME 上次状态更新时间
IOSMDM NUMBER(1) iOSMDM 是否是iOSMDM命令，0不是， 1是
EXT1 NVARCHAR2(64) 扩展属性1
EXT2 NVARCHAR2(16) 扩展属性2
Index
索引名称 类型 字段
AWS_MDM_IOS_COMMAND_PK PK ID
```

<a id="table-mdm_policy"></a>

## 91 MDM_POLICY 策略配置表

来源：PDF 第 68–69 页。

```text
Description
用来记录创建的策略配置。
Table
字段 类型 字段标题 注释
ID CHAR(36)
NAME NVARCHAR2(36) 名称
DESCRIPTION NVARCHAR2(200) 描述
FILE_NAME NVARCHAR2(36) 物理配置文件名称
STATUS NUMBER(2) 状态 1为启用， 2为停用
ALLOW_ROOT NUMBER(1) 是否允许越狱/Root
POLICYVERSION NUMBER 版本号
CREATETIME DATETIME 创建时间
UPDATETIME DATETIME 更新时间
Index
索引名称 类型 字段
[续 PDF 第 69 页]
AWS_MDM_POLICY_PK PK ID
```

<a id="table-mdm_policy_install"></a>

## 92 MDM_POLICY_INSTALL 策略配置安装表

来源：PDF 第 69 页。

```text
Description
策略配置在设备上的安装记录。
Table
字段 类型 字段标题 注释
ID CHAR(36)
POLICYID CHAR(36) 策略配置ID
DEVICEID CHAR(40) 设备ID
INSTALLVERSION NUMBER 安装的配置文件版本号
INSTALLTIME DATETIME 安装时间
Index
索引名称 类型 字段
AWS_MDM_POLICY_INSTALL_PK PK ID
AWS_MDM_POLICY_INSTALL_UN1 Unique POLICYID,DEVICEID
MAM 表
```

<a id="table-mam_recommend_app"></a>

## 93 MAM_RECOMMEND_APP 必备应用

来源：PDF 第 69–70 页。

```text
Description
必备应用，该表被缓存管理，AWSBPM服务启动后不允直接开库操作
Table
字段 类型 字段标题 注释
ID CHAR(36)
APPID NVARCHAR2(64) 应用ID
[续 PDF 第 70 页]
OSTYPE NUMBER(1) 操作系统类型 1-苹果、2-安卓
DEVICETYPE NUMBER(1) 设备类型 1-手机、2-平板
ORDERINDEX NUMBER(2) 显示顺序 代表必备应用顺序
Index
索引名称 类型 字段
AWS_MAM_RECOMMEND_APP_PK PK ID
```

<a id="table-mam_install"></a>

## 94 MAM_INSTALL 应用安装表

来源：PDF 第 70 页。

```text
Description
应用在设备上的安装记录
Table
字段 类型 字段标题 注释
ID CHAR(36)
APPID NVARCHAR2(64) 应用ID
DEVICEID CHAR(40) 设备ID 安装应用的设备
INSTALLTIME DATETIME 安装时间
INSTALLVERSION NVARCHAR2(16) 安装版本号 安装时的版本号
CURRENTVERSION NVARCHAR2(16) 当前版本号 设备上应用当前版本号
UNINSTALLED NUMBER(1) 是否已卸载 0未卸载， 1已卸载
Index
索引名称 类型 字段
AWS_MAM_INSTALL_PK PK ID
```

<a id="table-mam_update"></a>

## 95 MAM_UPDATE 应用升级表

来源：PDF 第 70–71 页。

```text
Description
应用在设备上的升级记录
Table
[续 PDF 第 71 页]
字段 类型 字段标题 注释
ID CHAR(36)
APPID NVARCHAR2(64) 应用ID
DEVICEID CHAR(40) 设备 安装应用的设备
UPDATETIME DATETIME 升级时间
UPDATEVERSION NVARCHAR2(16) 版本号 升级到的版本号
Index
索引名称 类型 字段
AWS_MAM_UPDATE_PK PK ID
```

<a id="table-mam_appuse"></a>

## 96 MAM_APPUSE 应用拉起记录表

来源：PDF 第 71 页。

```text
Description
应用在设备上的拉起使用记录
Table
字段 类型 字段标题 注释
ID CHAR(36)
APPID NVARCHAR2(64) 应用ID
DEVICEID CHAR(40) 设备 安装应用的设备
USETIME DATETIME 使用时间
APPVERSION NVARCHAR2(16) 版本号 使用时的版本号
Index
索引名称 类型 字段
AWS_MAM_APPUSE_PK PK ID
```
