# 平台建模 cmd 清单

> 用途：MCP 建模工具若要落地 `apply`（真正写入 BO/表单模型），只能走平台自带的建模请求。
> 本文记录从 7.1 GA 中挖出的 cmd 名称、参数与已验证行为。
>
> **性质说明**：这些是设计器控制台命令（`CONSOLE_M_*`），不是 SDK 公开 API。
> 它们随版本变化的风险高于 `SDK.getXxxAPI()`，使用前必须做版本回归。

## 0. 调用方式

与普通 cmd 完全一致，用**普通前端 SID** 即可调用，不需要控制台会话：

```bash
curl -s -X POST http://<host>:8088/r/jd \
  -H "Content-Type: application/x-www-form-urlencoded; charset=UTF-8" \
  --data-urlencode "cmd=CONSOLE_M_BO_DESIGN_BASEDATA_OPEN_JSON" \
  --data-urlencode "sid=<SID>" \
  --data-urlencode "boDefId=<boDefId>"
```

返回统一为 `ResponseObject`：`{"result":"ok","data":{...}}`，失败时 `result=error` 且
`data.desc` 带原因。

来源：`aws-infrastructure-app-7.1.GA.jar` 的
`com.actionsoft.bpms.bo.design.BODesignController` 与
`com.actionsoft.bpms.form.design.FormDesignerController`，
`@Mapping` 注解值即 cmd 名，方法参数名取自 `LocalVariableTable`。

---

## 1. BO 建模

### 1.1 读取

| cmd | 参数 | 返回 | 状态 |
|---|---|---|---|
| `CONSOLE_M_BO_DESIGN_BASEDATA_OPEN_JSON` | `boDefId` | 基本信息：`boName`/`boTitle`/`categoryName`/`boTypeLabel`/`target` | ✅ 已验证 |
| `CONSOLE_M_BO_DESIGN_MAP_GET_MAP_LIST_JSON` | `boDefId` | **完整字段数组**（设计器真实模型） | ✅ 已验证 |
| `CONSOLE_M_BO_DESIGN_INDEX_OPEN_JSON` | `boDefId` | 索引列表 + 可索引字段 | ✅ 已验证 |
| `CONSOLE_M_BO_DESIGN_VIEW_OPEN_JSON` | `boDefId` | 视图 SQL 配置 | 待验证 |
| `CONSOLE_M_BO_DESIGN_DISPLAY_OPEN_JSON` | `boDefId`,`mapId`,`componentId`,`source`,`prefix`,`suffix` | 组件展示配置 | 待验证 |
| `CONSOLE_M_BO_DESIGN_RELATION_DATA` | `dtype`,`keyId`,`fieldName` | 关系数据 | 待验证 |
| `CONSOLE_M_BO_DESIGN_ALL_META_DATAS` | `appId`,`searchType`,`query` | 应用下全部模型 | 待验证 |
| `CONSOLE_M_BO_DESIGN_GET_RECORD` | `boDefId` 等 | 计数，非模型内容 | ❌ 无实用价值 |

`MAP_GET_MAP_LIST_JSON` 的单个字段结构（16 个字段的 BO 实测）：

```jsonc
{
  "MAP_TYPE": "ENTITY",
  "ISDISPLAY": true,
  "FIELD_NAME": "ACTION_CODE",
  "FIELD_TITLE": "Java Handler 白名单编码",
  "FIELD_TYPE": "TEXT",
  "FIELD_LENGTH": 128,
  "FIELD_NULLABLE": true,
  "ISMODIFY": true,
  "ISCOPY": true,
  "ISENCRYPT": false,
  "DISPLAY_TYPE": "AWSUI.Text",
  "VALIDATETYPE": "",
  "VALIDATERULE": "",
  "VALIDATEERR": 0,
  "VALIDATETIP": "",
  "SET_VALIDATE": false,
  "TOOLTIP": "",
  "SEMANTIC_DESCRIPTION": "",
  "FIELD_DEFAULT": "",
  "COLUMN_WIDTH": 150,
  "FIELD_COMPONENT_SETTING": { "barWidth": "70%", "columnWidth": 150, "...": "..." },
  "FIELD_DEFAULT_VALUE_CONFIG": { "isDataLinkage": false, "isOpenCheck": false, "dataSource": {} },
  "component": { "name": "AWSUI.Text", "text": "单行文本", "color": "#0c6e9f", "icon": "&#xe86b;" },
  "config": { "designVersion": 2, "...": "..." },
  "id": "77aaa2a0-…", "rowid": "77aaa2a0-…", "UUID": "77aaa2a0-…",
  "isSave": true
}
```

> 这份 JSON 比 MCP `model.discover` 目前派生的 `platform-bo-model-json` 完整得多：
> 含组件配置、默认值配置、校验规则、列宽等。后续 `model.discover` 应改为直接调用此 cmd。

### 1.2 创建

| cmd | 参数（按顺序） | 说明 |
|---|---|---|
| `CONSOLE_M_BO_DESIGN_CREATE` | `appId`,`entityName`,`entityTitle`,`groupName`,`boType`,`viewType`,`viewSQL`,`target` | 建 BO，返回 `{type:"bo", id:<boDefId>, name}` |
| `CONSOLE_M_BO_DESIGN_CREATEBOANDITEM` | `appId`,`groupName`,`config` | 一步建 BO + 字段 |
| `CONSOLE_M_BO_DESIGN_CREATEMETADATA` | `appId`,`groupName`,`tableName`,`isImpData`,`datasource`,`createFailOperat`,`boTabName`,`target` | 从已有物理表反向生成 BO |
| `CONSOLE_M_BO_DESIGN_LOADBOITEMS` | `appId`,`groupName`,`tableName`,`isImpData`,`datasource` | 读物理表字段 |
| `CONSOLE_M_BO_DESIGN_CHECKBONAME` | `appId`,`boTabName`,`tableName`,`target`,`specifyPrefix` | 校验名称可用 |

**已验证的创建参数细节：**

- `target` 传**空串**。传 `BPM本地数据源` / `默认数据源` 都会报「模型[x]不存在」。
- `boType` 只判断是否等于 `VIEW`；建表用 `TABLE` 或任意非 `VIEW` 值。
- `entityName` 会被自动加应用表前缀。实测传 `BO_EU_MCP_CMD_PROBE`，实际建出
  **`BO_EU_BO_EU_MCP_CMD_PROBE`**。因此应传不带前缀的名字，并从返回的 `name` 读真实表名。
- `entityTitle` 即模型标题，`groupName` 即分类。

### 1.3 写入

| cmd | 参数（按顺序） | 作用 |
|---|---|---|
| `CONSOLE_M_BO_DESIGN_MAPS_SAVE` | `boDefId`,`data`,`boTitle`,`boDefName`,`indexes` | **写字段 + 索引**（核心） |
| `CONSOLE_M_BO_DESIGN_BASEDATA_SAVE` | `appId`,`boDefId`,`entityTitle`,`collection`,`groupName`,`boType`,`master`,`ro` | 改标题/分类/主从 |
| `CONSOLE_M_BO_DESIGN_DISPLAY_SAVE` | `boDefId`,`mapId`,`columnWidth`,`componentId`,`componentSetting`,`inputWidth`,`inputHeight`,`componentExtendCode`,`tooltip`,`displayRule` | 改单个字段的组件与展示 |
| `CONSOLE_M_BO_DESIGN_INDEX_SAVE` | `boDefId`,`indexType`,`fieldName`,`indexComment` | 单条索引 |
| `CONSOLE_M_BO_DESIGN_RELATION_SAVE` | `params`(JSON) | 表间关系 |
| `CONSOLE_M_BO_DESIGN_SMARTUPDATE` | `boDefId`,`convertFieldArrStr` | 批量改字段 |
| `CONSOLE_M_BO_DESIGN_UPDATE_PROPS_TO_OTHER_MODEL` | `ids`,`itemProps` | 字段属性同步到其它模型 |
| `CONSOLE_M_BO_DESIGN_SAVEHASHFIELDS` | `boDefId`,`hashFields` | 哈希字段 |
| `CONSOLE_M_BO_DESIGN_UPGRADE_MODEL_VERSION` | `boDefId` | 升模型版本 |

**`MAPS_SAVE` 已验证的语义：**

1. 服务端链路：`BOService.updateBOModel(boDefId, boTitle, boDefName)`
   → `BOIndexService.saveIndexes(boDefId, indexes)`
   → `BOItemService.saveMaps(boDefId, data, "bo")`。
2. `data` 是**完整字段数组的 JSON 字符串**，结构与 `MAP_GET_MAP_LIST_JSON` 的返回一致。
3. **整表替换语义**：第二次提交 2 个字段，第一次的 1 个字段被整体替换，
   不是增量追加。因此 apply 必须先读回全量、改完再整体提交。
4. 每个字段对象**必须带 `id`/`rowid`/`UUID`**，缺一个就报
   `NullPointerException: Cannot invoke "String.startsWith(String)" because "id" is null`
   （`BOItemService.saveMaps:651`）。新建字段时自己生成 UUID 即可。
5. 改名会体现在返回的 `convertFieldArr`：`[{oldTitle, newTitle, fieldName}]`。
6. `boDefName` 必须是**真实表名**（带应用前缀的那个）。

实测成功返回：

```json
{"result":"ok","data":{"type":"bo","id":"530a2ea9-…","name":"BO_EU_BO_EU_MCP_CMD_PROBE",
 "convertFieldArr":[{"newTitle":"探针字段改名","fieldName":"PROBE_NAME","oldTitle":"探针字段"}]}}
```

### 1.4 删除

| cmd | 参数 | 说明 |
|---|---|---|
| `CONSOLE_M_BO_DESIGN_REMOVE` | `appId`,`groupName`,`boDefId` | 删整个 BO，✅ 已验证 |
| `CONSOLE_M_BO_DESIGN_MAP_REMOVE` | `boDefId`,`mapId` | 删单个字段（也可用 MAPS_SAVE 整表替换） |
| `CONSOLE_M_BO_DESIGN_INDEX_DELETE` | `indexList`,`boDefId` | 删索引 |

---

## 2. 表单建模

来源 `FormDesignerController`，共 92 个 cmd。与建模直接相关的：

### 2.1 读取

| cmd | 参数 | 说明 |
|---|---|---|
| `CONSOLE_M_FORM_DESIGNER_PLUS_GETJSON` | `appId`,`categoryName`,`formDefId`,`formTitle`,`templateId`,`formDataSource`,`formItemId`,`extParam` | 读表单完整定义 |
| `CONSOLE_M_FORM_DESIGN_OPEN` | `formDefId`,`pageType`,`appId` | 打开设计器页 |
| `CONSOLE_M_FORM_DESIGN_UITREEJSON` | `formId`,`pid`,`fromItemId`,`boName` | 控件树 |
| `CONSOLE_M_FORM_DESIGN_FORM_CONTROL_JSON` | `formItemDefId`,`formDefId` | 单个控件配置 |
| `CONSOLE_M_FORM_DESIGN_BASEDATA_OPEN` | `formDefId`,`client` | 表单基本信息 |

### 2.2 创建

| cmd | 参数 | 说明 |
|---|---|---|
| `CONSOLE_M_FORM_DESIGN_CREATEPAGE_JSON` | `appId`,`groupName`,`formId` | 新建表单 |
| `CONSOLE_M_FORM_DESIGN_CREATE_AND_MAPS_SAVE` | `appId`,`isCreate`,`formName`,`formType`,`createFormData`,`columnType` | 新建并初始化 |
| `CONSOLE_M_FORM_DESIGN_CREATE_AND_MAPS_SAVE_AJAX` | `formDefId`,`formFileName`,`formItemDefId`,`themeAppId`,`layoutType`,`categoryName`,`themeStructure` | 同上（AJAX） |

> **这几个不是界面实际走的链路。** 在前台浏览器抓包，新建表单时只有
> `CONSOLE_M_FORM_DESIGNER_SAVE` 一个写请求（见 §2.5）。`CREATE_AND_MAPS_SAVE` 走的是
> `FormListWeb.saveTemplateHtml` → `FormCreateUtil.getContent` → `FormThemeManager.getInstance`，
> 主题解析返回 null 时就报 `构造风格实例对象失败`，不要采用。

### 2.3 写入

| cmd | 参数 | 说明 |
|---|---|---|
| `CONSOLE_M_FORM_DESIGNER_SAVE` | `appId`,`categoryName`,`id`,`formItemId`,`define`,`extParam` | **保存表单定义**（核心） |
| `CONSOLE_M_FORM_DESIGN_STORE_SAVE` | `formItemDefId`,`formDefId`,`pageNum`,`gridSetting`,`xmlFile`,`sheetOrderBy`,`icon`,`gridControl`,`conditionControl`,`summaryControl`,`ruleControl` | 保存控件 |
| `CONSOLE_M_FORM_DESIGN_HTMLEDIT_SAVE` | `formDefId`,`templateFileName`,`htmlContext`,`formItemDefId`,`clientType`,`themeAppId`,`scheme`,`hiddenFields`,`newTitle` | 保存 HTML 模板 |
| `CONSOLE_M_FORM_DESIGN_BASEDATA_SAVE` | `formDefId`,`formTitle`,`groupName`,`master`,`isSupport`,`url`,`urlHeight` | 表单基本信息 |
| `CONSOLE_M_FORM_DESIGN_SETVALIDATE_SAVE` | `formItemDefId`,`formDefId`,`boDefId`,`mapId`,`validateType`,`validateErr`,`validateTip`,`validateRule` | 控件校验 |
| `CONSOLE_M_FORM_DESIGN_ADD_DATASOURCE_ACTION` | `formDefId`,`boModelId`,`modifyData`,`client` | 添加数据源 |
| `CONSOLE_M_FORM_DESIGN_SAVE_UPLOAD_CONTENT` | `formDefId`,`formItemDefId`,`clientType`,`uploadHtmlName`,`content`,`scheme` | 上传内容 |

### 2.4 删除

| cmd | 参数 |
|---|---|
| `CONSOLE_M_FORM_DESIGN_REMOVE` | `groupName`,`formDefId` |
| `CONSOLE_M_FORM_DESIGN_DATASOURCE_REMOVE` | `formDefId`,`formItemDefIds` |
| `CONSOLE_M_FORM_DESIGN_REVOME_FORM_CLIENT` | `formDefId`,`clientType`,`themeAppId` |

### 2.5 `CONSOLE_M_FORM_DESIGNER_SAVE` 的 `define`（✅ 已在 7.1 GA 实测）

**请求参数**

| 参数 | 说明 |
|---|---|
| `appId` | 表单所属应用 ID |
| `categoryName` | 表单分类。传错会被改分类，必须与表单当前分类一致 |
| `id` | 表单 ID（`formDefId`） |
| `formItemId` | **空串 = 保存主表单项**；非空 = 保存该 ID 的栅格（子表）项 |
| `define` | 整段 JSON 字符串，结构见下 |
| `extParam` | 空串可用 |

成功返回 `{"result":"ok","data":{"indexs":{<boDefId>:[]}}}`。

**`define` 顶层**

| 键 | 类型 | 说明 |
|---|---|---|
| `formConfig` | object | 表单主体，见下 |
| `fieldHasMap` | object | `{表单项 id 或系统字段名: {"pc":bool,"m":bool}}`，控制该字段在 PC/移动端是否可见 |
| `gridHasMap` | object | 栅格字段映射；无栅格时为 `{}` |
| `renameFlat` | object | 改字段名指令；无则 `{}` |
| `deleteField` | object | `{<boDefId>: ["字段名", …]}`；无则 `{}` |
| `isCreate` | bool | 新建流程里为 `true`，保存已有表单为 `false` |
| `qrCodeLink` | string | 无则空串 |
| `formStyleExtension` | array | 无则 `[]` |

**`formConfig` 关键键**

`id`、`boDefId`、`boDefName`（真实表名，含应用前缀）、`boTitle`、`formTitle`、
`fieldDeleteSync`（bool）、`fieldDeleteSyncType`（如 `PC_TO_MOBILE`）、
`config`（labelWidth/theme/pcNavConfig/…）、`event`、`validate`、`layout`、`layoutMobile`、
`grids`、`fieldGrids`、`fields`、`indexs`、`extendAICopilotConfig`。

`fields` 每个元素的形态（实测 19 个键）：

```jsonc
{
  "fieldName": "PROBE_NAME",
  "componentId": "AWSUI.Text",
  "extendCode": "", "defaultValue": "", "helpInfo": "",
  "boDefId": "5083bacf-…", "boDefName": "BO_EU_MCP_PROBE_APPLY_BO",
  "componentSetting": { "label": "探针名称", "dataSource": { "type": "" } },
  "label": "探针名称",
  "isDisplay": true, "required": false, "readonly": false,
  "security": { "readonly": false, "display": true, "required": false },
  "showRule": "",
  "iconFont": { "code": "&#xe86b;", "color": "#0c6e9f" },
  "columnWidth": 150,
  "id": "38d31d62-…",          // 与 layout 里的子项 id 相同
  "fieldType": "TEXT", "fieldLength": "64"
}
```

- 平台系统字段（`CREATEDATE`/`CREATEUSER`/`UPDATEDATE`/`UPDATEUSER`/`ISEND`/`ORGID`/`ID`/`BINDID`）
  也会出现在 `fields` 里，它们的 `fieldHasMap` 是 `{"pc":false,"m":false}`。
- `layout` / `layoutMobile` 的 `children[].id` 与 `fields[].id` **必须一致**，这是两者唯一的关联键。

**五条实测结论（都踩过）**

1. **`formItemId` 非空会走栅格分支**：平台强制 `setGrid(true)`，并把 `define.gridSetting`
   原样写入。`define` 里没有 `gridSetting` 时写入空串，设计器下次读取会在
   `RuntimeBuildGridVueJsonImpl.fixGeneralBtn` 里 `JSON.parseObject("")` 抛异常，
   整个表单 500。**保存主表单必须传空串。**
2. **每次保存都会让 BO 模型版本 +1**，即使只改一个字段标签（实测从 `2@…14:07:56` 起每次递增）。
3. **加字段 = 在 `fields` + `layout` + `layoutMobile` + `fieldHasMap` 四处同时加**，
   保存后 BO 自动新增列（实测新增 `PROBE_TMP` TEXT(32)，`model.discover` 立即可见）。
   只加 `fields` 不加 `layout`，字段会存在但不出现在表单上。
4. **删字段必须显式放在 `define.deleteField` 里**，形如
   `{"5083bacf-…": ["PROBE_TMP"]}`；只从 `fields` 里删不会删 BO 字段。平台侧走
   `BOItem.remove(BOModel, BOItemModel)`。
5. **保存不会清理旧的 `<formItem>`**：一旦产生重复项，只能用
   `CONSOLE_M_FORM_DESIGN_REMOVE` 删掉整张表单重建。

**新建表单同样走这个 cmd（✅ 实测）**

不需要 `CREATE_AND_MAPS_SAVE`。判定依据是缓存，不是参数：

```java
FormModel model = FormCache.getInstance().getModel(id);
if (model == null) {                       // 缓存里没有 ⇒ 新建
    model = new FormModel();
    model.setAppId(appId);
    model.setCategoryName(categoryName);
    isNew = 1;
}
...
if (isNew) templateFile = FormDesignUtil.getTemplateFileJSON(...);   // 生成 .htm 模板
```

因此新建的调用方式是：

- `id` 传一个全新的 UUID（缓存中不存在）
- `define.formConfig.id` 与这个 UUID 一致
- `define.isCreate = true`
- `formItemId` 传空串

平台会自动生成 `<app>/template/form/<categoryName>-<formTitle>.htm` 与 `_m.htm`，
并把相对文件名写进 `formItemDef.templateFile`，例如
`{"tablet":"","pc":"MCP探针-MCP新建验证表单.htm","mobile":"MCP探针-MCP新建验证表单_m.htm"}`。
返回仍是 `{"result":"ok","data":{"indexs":{…}}}`。

实测：以新 UUID `49414766-bfa7-42e6-a487-6be5e856a49f` 新建「MCP新建验证表单」，
得到 4824 字节的 XML、1 个 `formItem`、无栅格，`PLUS_GETJSON` 立即可读；
`CONSOLE_M_FORM_DESIGN_REMOVE` 删除后 XML 与两个 `.htm` 模板一并清理。

结论：**新建与修改是同一条链路**，`apply` 不需要两段式设计。

---

## 3. 版本约束：6.4 GA – 7.x 表单建模即 BO 建模

**这一段决定了 apply 的设计边界，必须先读。**

在 6.4 GA 到 7.x 这个版本区间，平台的产品形态是「用表单来驱动 BO 建模」：新建一个业务
表单时，设计器会连带创建它的 BO 和字段；改表单字段时，会连带改 BO 字段甚至物理表列。
也就是说**调用表单保存请求会直接改写 BO 模型**，两者不是独立的两层。

这一点在 `FormDesignerPlusWeb.saveFormDesign` 的字节码里可以逐条对上：

| 触发键（`define` 里） | 对 BO 的实际动作 | 字节码位置 |
|---|---|---|
| `deleteField` | 删除 BO 字段（JSON：`{字段名: …}`） | `saveFormDesign` 偏移 164–433 |
| `renameFlat` | 逐项改 BO 字段名：读 `boDefName`/`boItemId`/`newFieldName`，调 `alterTableFieldName(boDefName, old, new)`，并重写引用该字段的索引 | 偏移 528–1064 |
| `boItems` | 图标/栅格等配置里回写 `boItems` 数组 | 偏移 899–1058 |
| 表单未绑 BO 时 | 调 `BOService.createBOAndItem(appId, groupName, {boDefId,boDefName,boTitle,items})` **直接建 BO + 字段** | 偏移 4285、4720 |

`alterTableFieldName(String, String, String)` 是 `FormDesignerPlusWeb` 自己的方法，实际执行
`ALTER TABLE … CHANGE COLUMN` 级别的 DDL。所以「改个表单字段名」在库层面是改表结构。

另外两条相关约束：

- `ManagedControl.isManaged(model)` 为真时直接抛
  `AWSForbiddenException("模型受管操作被拒绝")`（`_platform.infra` 的 i18n 文案）。
  托管应用下的模型不可改。
- `FormModel.setFieldDeleteSync(boolean)` / `setFieldDeleteSyncType(String)` 控制
  「删表单字段是否同步删 BO 字段」，实测既有表单这两个值是 `true` / `PC_TO_MOBILE`。

### 对 MCP 建模工具的直接后果

1. **`model.apply` 不能把 BO 和表单当成两份独立文档来写。** 一次表单 apply 可能同时
   产生 BO 变更（新增字段、删字段、改字段名、甚至建表）。这一条已实测确认：加字段、
   删字段都通过 `CONSOLE_M_FORM_DESIGNER_SAVE` 直接落到 BO，且每次保存都会递增 BO 版本号。
2. **差异必须双向收敛**：表单计划里的字段增删要同时映射到 BO 计划，否则会出现
   「表单改了、BO 没改」或反之的半成品状态。
3. **`model.discover` 必须先读表单再读 BO**，才能看到一次表单保存带来的 BO 侧变化；
   现有「BO 与 Form 分开 discover」的口径不够。
4. **apply 的失败恢复比 BO 单独处理复杂**：`renameFlat` 已经改了物理列之后再失败，
   回滚成本很高。计划里必须把这种操作标成不可自动回滚，并要求确认令牌。
5. **托管模型要显式拦截**：`ManagedControl.isManaged` 为真时直接拒绝，不要等平台抛异常。

---

## 4. 已验证的完整闭环

### 4.1 BO

在一次性探针 BO 上跑通，随后已删除，现场无残留：

1. `CHECKBONAME` → 名称可用（返回 `ok` 无 data）
2. `CREATE`（`target=""`）→ `boDefId=530a2ea9-…`，实际表名 `BO_EU_BO_EU_MCP_CMD_PROBE`
3. `MAPS_SAVE` 写 1 个字段 `PROBE_NAME` TEXT(64) → 「保存成功」
4. `MAPS_SAVE` 整表替换为 2 个字段（`PROBE_NAME` 改名 + 长度 128、`PROBE_AMOUNT` NUMBER）
   → 回读 2 个字段，`convertFieldArr` 记录改名
5. `model.list`（MCP 工具）立即看到新 BO，**运行时缓存自动刷新，无需重启**
6. `REMOVE` → 删除成功，`model.list` 回到 48 条

### 4.2 表单（含对 BO 的连带写入）

探针现场：表单 `8feb4901-3e7f-4755-9a49-72d24e01877d`（`MCP探针表单`，分类 `MCP探针`），
绑定 BO `5083bacf-2a15-4a76-b2fd-942d459f1c11`（`BO_EU_MCP_PROBE_APPLY_BO`，初始 2 个字段）。
全部通过 `CONSOLE_M_FORM_DESIGNER_SAVE`（`formItemId=""`）驱动：

| 步骤 | 请求要点 | 结果 |
|---|---|---|
| 0. 新建 | 新 UUID 作 `id`，`define.formConfig.id` 同值，`isCreate=true`，`formItemId=""` | 生成 XML（4824 B，1 个 `formItem`，无栅格）与 `<分类>-<标题>.htm`/`_m.htm`，`PLUS_GETJSON` 立即可读 |
| 1. 读取 | `CONSOLE_M_FORM_DESIGNER_PLUS_GETJSON` | `ok`，返回 `formContext`/`formDesignContext` |
| 2. 无改动保存 | `define` 原样回传 | `ok`，`indexs` 返回 `{boDefId: []}`，XML 仍 1 个 `formItem` |
| 3. 改标签 | `fields[0].label`→「探针名称A」 | `ok`，XML 中标签已改；**BO 版本号同步 +1** |
| 4. 还原标签 | 原 `define` | `ok` |
| 5. 加字段 | `PROBE_TMP` TEXT(32) 写入 `fields`/`layout`/`layoutMobile`/`fieldHasMap` | `ok`，BO 多出 `PROBE_TMP TEXT(32)` |
| 6. 删字段 | `deleteField={"5083bacf-…":["PROBE_TMP"]}` | `ok`，BO 回到 `PROBE_NAME`/`PROBE_AMOUNT` 两个字段 |

结论：**表单保存是一条会改写 BO 的写路径**，而且不需要走 BO 侧 cmd。BO 与表单不是两份
可以各自提交的文档，`apply` 必须按「一次表单保存 = 表单 + BO 联合变更」建模。

清理方式：`CONSOLE_M_FORM_DESIGN_REMOVE`（`groupName` + `formDefId`）。删除后
`PLUS_GETJSON` 返回 `ok`（空壳），不会报错。

---

## 5. 对 MCP 建模工具的影响

- **`apply` 从「不可实现」变为「可实现但有版本耦合风险」**。原先「平台没有公开保存入口」
  的结论仍成立（没有 SDK API），但设计器 cmd 是可用的替代入口。
- **表单侧只有一个写入口**：`CONSOLE_M_FORM_DESIGNER_SAVE` 同时承担新建与修改，判定依据是
  `id` 是否已在 `FormCache` 中。`apply` 不需要先建壳再写内容，一次请求即可；但必须传
  `formItemId=""`（否则会走栅格分支），且 `define` 必须是完整定义而不是增量补丁。
- `model.discover` 应改为调用 `MAP_GET_MAP_LIST_JSON` / `PLUS_GETJSON`，快照从「派生 JSON」
  升级为「设计器真实模型」，同时消除 `componentSetting` 之类的比对噪声。
- `model.plan` 的差异路径也要改成基于真实模型的字段命名（`FIELD_NAME`/`FIELD_LENGTH`…），
  现有的 `items[name=…].length` 口径需要迁移或做兼容层。
- 安全边界必须收紧：这些 cmd 能改任意 BO，必须限定 `appId` 白名单，并在 apply 前做
  基线校验和比对（沿用 `ModelChangePlan` 的 `baseChecksum`）。

---

## 6. MCP 对外参数的最小化与默认值补齐

**原则**：MCP 只收「需求里说得出来的东西」，平台必需但需求给不出的属性一律由服务端补齐。
不要把 §2.5 那份 30 多个键、约 10KB 的 `define` 直接暴露成工具入参。

### 6.1 最小入参

BO：

```jsonc
{ "name": "BO_LEAVE_APPLY", "title": "请假申请",
  "fields": [ { "name": "APPLICANT", "title": "申请人", "type": "TEXT" },
              { "name": "DAYS",      "title": "天数",   "type": "NUMBER" } ] }
```

表单：

```jsonc
{ "title": "请假申请单", "boName": "BO_LEAVE_APPLY",
  "fields": [ { "name": "APPLICANT", "component": "Text" },
              { "name": "DAYS",      "component": "Number" } ] }
```

只有下面这几类属性不可默认，缺了必须报错而不是猜：

- `modelType`；
- 模型的 `name` / `title`；
- 表单绑定的 `boName`；
- 每个字段的 `name` 与 `type`（表单侧是 `component`）。

### 6.2 四层默认来源（优先级从高到低）

| 层 | 来源 | 例子 |
|---|---|---|
| 1 | 用户显式值 | 字段长度、必填、默认值 |
| 2 | **基线克隆**：同一 BO / 同一分类下已有模型 | 组件配置 `componentSetting`、`config` 主题、`iconFont` |
| 3 | 类型默认 + 平台常量 | 长度、`columnWidth`、`nullable`、`isDisplay` |
| 4 | 服务端生成 | `id`/rowid/UUID、`templateFile` 文件名的分类前缀 |

克隆是这里最有价值的一层：表单的 `config`（主题、标签宽度、导航）和字段的组件配置
在同一个应用里几乎都一样，直接复制同分类最近一张表单，比手写默认值更接近平台预期。

### 6.3 可默认属性清单

BO 字段：`length`（TEXT 64 / NUMBER 128 / 其它按类型）、`nullable=true`、
`isDisplay=true`、`isCopy=true`、`columnWidth=150`、`isEncrypt=false`、
`componentId` 由类型映射（TEXT→`AWSUI.Text`、NUMBER→`AWSUI.Number`、DATE→`AWSUI.Date`）、
`validateType`/`validateRule`/`tooltip` 空、`defaultValue` 空。

表单：`layout`/`layoutMobile`（按 `fields` 顺序每字段一容器自动生成）、
`fieldHasMap`（全部 `{"pc":true,"m":true}`）、系统字段（`CREATEDATE` 等 8 个）自动补，
`grids`/`fieldGrids`/`renameFlat`/`deleteField`/`gridHasMap` 空、
`config`/`extendAICopilotConfig` 从基线克隆、`templateFile` 由平台按
`<categoryName>-<formTitle>` 生成、`indexs` 空。

### 6.4 约束

1. 补齐只发生在 plan/apply 的**展开阶段**；`discover` 仍返回平台的完整真实模型，
   不能把默认值当成事实回读。
2. 补齐不得覆盖用户显式值；冲突时以用户值优先，并在计划的 `warnings` 里记录被忽略的默认项。
3. 补齐后必须重新跑 `validate`（字段名唯一、类型合法、`layout` 与 `fields` 的 id 一一对应）。
4. 补齐规则要有单测：同一份最小入参两次展开必须得到相同结果（除 UUID 与时间）。

### 6.5 实测：最小入参直接落库（7.1 GA）

2026-11-05 在 7.1 GA 上做了两组验证，均只调用一次
`CONSOLE_M_FORM_DESIGNER_SAVE`（`formItemId=""`、`isCreate=true`）。

**A. 绑定已有 BO，新建表单**

```jsonc
{ "title": "MCP最小入参验证表单",
  "boName": "BO_EU_MCP_PROBE_APPLY_BO",
  "fields": [ { "name": "PROBE_NAME",   "component": "Text" },
              { "name": "PROBE_AMOUNT", "component": "Number" } ] }
```

结果：表单 `c346bb22-ed0c-415d-8fde-d88605a973e0`（「MCP最小入参验证表单」，分类
`MCP探针`）。`PLUS_GETJSON` 回读 10 个字段（2 业务 + 8 系统），`layout`/`layoutMobile`
各 2 个容器；`model.list` 与 `model.discover` 立即可见；原 BO 字段未变。

**B. 一次保存同时新建 BO + 表单**

```jsonc
{ "title": "MCP最小入参演示表单",
  "boName": "BO_EU_MCP_MINIMAL_DEMO",
  "boTitle": "MCP最小入参演示模型",
  "fields": [ { "name": "DEMO_NAME",   "title": "名称", "component": "Text" },
              { "name": "DEMO_AMOUNT", "title": "金额", "component": "Number" } ] }
```

结果：新建 BO `b9cbac93-2be0-41dd-ad87-260bafdd57a0`（`BO_EU_MCP_MINIMAL_DEMO`，
2 个字段）和表单 `1a5b354c-d7be-4079-8bc5-2371e5fa215f`（「MCP最小入参演示表单」）。
表单回读 8 个系统字段 + 2 个业务字段；BO 的 `target=BPM本地数据源`、
`boTypeLabel=表(Table)`，分类 `MCP探针`。

**触发规则（与 `FormDesignerPlusWeb.saveFormDesign` 字节码对齐）**

1. `formConfig.boDefId` 传 BOCache 中不存在的新 UUID，且 `boDefName` 以 `BO_` 开头时，
   平台走 `BOService.createBOAndItem(appId, categoryName,
   {boDefId, boDefName, boTitle, items})`，一次保存同时建 BO、建 `BINDID` 索引、建表单。
2. 新 BO 路径下 `fields` 只放业务字段；8 个系统字段由平台在建 BO 后自动补入表单。
   若显式带系统字段，只有 `isSysField=true` 的项会被 `parseConfigToBOItemArr` 跳过。
3. `boDefName` 不以 `BO_` / `VIEW_` 开头时平台会再加应用表前缀；最小入参应传完整表名。
4. 绑定已有 BO 时，`fields` 要包含 8 个系统字段（可从同分类基线表单克隆），
   `layout` / `layoutMobile` 只放业务字段，`fieldHasMap` 对系统字段写
   `{"pc":false,"m":false}`。
5. 回读时平台会把系统字段排在 `fields` 前面；布局仍只含业务字段。不要用 `fields`
   顺序做断言。

**代码落点**

- `FormDefineBuilder`（`.../service/FormDefineBuilder.java`）实现上述展开：
  已有 BO → `BIND`，没有 BO → `CREATE`；基线克隆、类型默认、系统字段、
  `layout`/`fieldHasMap`/`indexs` 一次生成。
- `FormDefineBuilderTest` 覆盖绑定、新建、最小入参里的系统字段被忽略、无基线时合成系统字段、
  忽略 UUID 后的确定性，共 32 项通过。
- `ModelInputExpander` 仍只服务 `model.plan` / `validate` 的派生快照；两套展开不要混用。

### 6.6 实测：`model.apply` 写表单（7.1 GA）

2026-11-06 用 MCP 工具链跑通 `model.plan` → `model.apply`，一次保存同时新建 BO 和表单：

- 计划 `f58c1675-b30e-4a8f-82d5-cd1890a75fc5`，最小入参只给表单标题、`boName`/`boTitle`、
  分类和应用，以及两个字段的 `name`/`title`/`component`；
- 表单 `d0c5ccea-a2aa-4dc6-bdba-b529b21c9da8`「MCP Apply 演示表单」；
- BO `a1e4ab12-5333-4727-9793-8943a86b0bb5`（`BO_EU_MCP_APPLY_DEMO`），字段
  `APPLY_NAME` / `APPLY_AMOUNT`；
- `apply` 返回 `APPLIED`，`models` 中 FORM 与 BO 都是 `VERIFIED`，`errors` 为空；
- 回读 `define` 的 `fields` 里 `APPLY_NAME` 的 label 是 `Apply Name`，标题也保留了空格。

**实现要点**

- `ModelPlanService` 在计划里同时保存**原始最小入参**（`requested`）和展开后的派生快照；
  `apply` 用原始入参重新展开设计器 `define`，派生快照只用于计划和校验。
- `ModelApplyService` 通过 `PlatformCmdClient` 用 `UserContext.getSessionId()` 自调用
  `CONSOLE_M_FORM_DESIGNER_SAVE`；基址默认 `http://127.0.0.1:8088`，可用系统属性
  `mcp.platform.baseUrl` 或环境变量 `MCP_PLATFORM_BASE_URL` 覆盖。
- `allowMissingBo`：CREATE 表单允许 `boName` 指向尚不存在的 BO，由平台在保存时创建；
  4 参数展开接口保持原有严格语义，避免影响 `model.plan` 的更新场景。
- 计划要求确认时必须传 `model.plan` 返回的 `confirmToken`；`mode=PUBLISH`、BO 单独 apply、
  DELETE 目前直接拒绝。
- 平台会去掉 `payload` 参数里的空白。经过 `mcpserver_execute` 传最小入参、以及写回
  `define` 时，客户端把字符串里的空格序列化成 `\u0020`，JSON 解析后仍是空格；实测标题和
  `Apply Name` 都完整保留。

### 6.7 实测：UPDATE、确认令牌与 BO 单独 apply（7.1 GA）

2026-11-06 补齐了 apply 的 UPDATE 与 BO 路径。

**UPDATE 与确认令牌（FORM）**

- 新建表单 `b3587df4-9053-49dd-8174-6336fba706e7` + BO `069140c4-df99-47c4-bbdd-50cf413a4349`，
  UPDATE 最小入参加 `DEMO_NOTE` 并改标签；`model.plan` 返回 `requiresConfirmation=true`，
  带 `confirmToken` 的 `model.apply` 返回 `APPLIED`，回读标签、3 列 layout、BO 3 列都正确。
- 负向：同一表单再生成 UPDATE 计划，不传 token 返回
  `CONFIRMATION_REQUIRED`（「计划需要确认令牌：请传 model.plan 返回的 confirmToken」）。
- 期间发现 UPDATE 最小入参不带 `boName`/`boModelId` 时 apply 会报 `INVALID_ARGUMENT`。
  修复：`ModelApplyService` 从基线 define 的 `formConfig.boDefId` 取回退 BO id，再按
  `BOCache.getModel` 解析。复验表单 `189baae2-e85c-48e6-af39-df910560e701` +
  BO `5a99d910-d7ea-41d4-bee9-8161be3f6010`：UPDATE 不带 boName，加 `U_NOTE`、改标签，
  `APPLIED`，layout/BO 均 3 列。
- 两组测试表单/BO 均已删除。

**BO 单独 apply**

- CREATE：计划 `1a3d8f3e-d101-4965-b76c-8a4e38ebd4e5` → BO
  `e54bd28e-0935-47c9-980e-dd7258b44463`（`BO_EU_MCP_BOAPPLY_DEMO`），字段
  `BO_NAME` TEXT(64)、`BO_AMOUNT` NUMBER(128)，`APPLIED` / `VERIFIED`。
- UPDATE：计划 `449e7768-f865-465e-b57c-8e984b4d0103`，加 `BO_NOTE` TEXT(128)、
  改 `BO_NAME` 标签；`requiresConfirmation=true`，带 token 后 `APPLIED`；回读 3 个字段，
  已有字段的 `id` 保持不变。
- 测试 BO 已删除，无残留。

**BO 写入的三个坑（都已实测）**

1. `CONSOLE_M_BO_DESIGN_CREATE` 返回的 `name` 是**标题**，不是表名。真实表名必须用
   `CONSOLE_M_BO_DESIGN_BASEDATA_OPEN_JSON` 的 `data.boName` 读取。
2. 平台会给 `entityName` 自动加应用前缀 `BO_EU_`。最小入参的 `name` 应传**不带前缀**的
   实体名；传 `BO_EU_X` 会建出 `BO_EU_BO_EU_X`。
3. `CONSOLE_M_BO_DESIGN_MAPS_SAVE` 是**整表替换**。更新时必须先读
   `MAP_GET_MAP_LIST_JSON`，按 `FIELD_NAME` upsert 并保留原 `id/rowid/UUID`；
   `indexes=""` 不会清索引（实测主键与 BINDID 索引仍在）。字段对象可以直接用 28 键结构
   构造，不必克隆已有 BO 模板。

**实现落点**

- `BoItemBuilder`：把最小字段展开成 28 键 BO 字段对象，更新时保留原 id 与未覆盖配置。
- `PlatformCmdClient.callArray`：兼容 `MAP_GET_MAP_LIST_JSON` 的裸数组响应。
- `ModelApplyService.applyBo`：CREATE 走 `CREATE` + `BASEDATA` + `MAPS_SAVE`；UPDATE 走
  `MAP_GET` + upsert + `MAPS_SAVE`；保存后 `discover(BO)` 回读并把真实 `MODELID/MODELNAME`
  回写计划行。
- `BoItemBuilderTest` 覆盖新增/更新/未知类型/缺 name，21 项通过。

### 6.8 DELETE 实测与系统字段标记（7.1 GA）

**DELETE 两条路径（均已实测）**

- BO：`model.plan`（`operation=DELETE`，`modelId` 为 BO id）→ `model.apply` 带 token →
  `APPLIED` / `DELETED` / `VERIFIED`。走 `CONSOLE_M_BO_DESIGN_REMOVE`
  （`appId`、`groupName`、`boDefId`）。
- FORM：同样的 plan/apply 流程，走 `CONSOLE_M_FORM_DESIGN_REMOVE`
  （`groupName`、`formDefId`）。删除表单不会删除绑定的 BO；需要时另外删 BO。
- 删除后 `snapshots.discover` 必须返回 `MODEL_NOT_FOUND` 才算 `VERIFIED`；仍能读到则记
  `PARTIAL` 并写 `CACHE_NOT_VERIFIED`。

**系统字段必须带 `isSysField=true`**

用无基线的表单（分类下已没有可克隆的表单）绑已有 BO 时，`FormDefineBuilder` 会合成
8 个系统字段。平台会把它们当成业务字段去 `ALTER TABLE`：

```
Duplicate column name 'BINDID'
AWSIllegalArgumentException: 新增[CREATEDATE]失败
```

结果是表单已创建、但保存请求 400。修复：系统字段（无论克隆还是合成）都写入
`isSysField=true` 和 `isHidden=true`；平台据此跳过 BO 列变更。修复后同一场景返回
`APPLIED`，回读 8 个系统字段的 `isSysField` 均为 `true`，业务字段为 `null`。

**发布状态**

表单与 BO 都没有 PUBLISH 状态。`model.plan` 的 `mode` 现在只接受 `DRAFT`，
传 `PUBLISH` 直接报 `INVALID_ARGUMENT`；`model.apply` 的结果固定 `published=false`。

### 6.9 字段变更、布局与发布版同步（7.1 GA）

**字段删除/改名真正落到 BO**

FORM UPDATE 时，`ModelApplyService` 用基线表单的业务字段与最小入参做差集：

- 删除：写 `define.deleteField = {boDefId: ["FIELD_NAME", ...]}`；
- 改名：最小字段显式给 `renameFrom`（或 `oldName`），写
  `define.renameFlat = {"旧字段名": {"boDefName": "...", "boItemId": "...", "newFieldName": "新名"}}`；
- 只对基线表单上出现过的字段做差集，避免误删 BO 上仅存在于表结构的列。

实测：新建 BO 字段 `A_NAME`/`A_AMOUNT`，UPDATE 为 `B_NAME`（renameFrom=A_NAME）+ `A_NOTE`，
省略 `A_AMOUNT`；保存后 BO 字段为 `['B_NAME','A_NOTE']`，改名保留数据，删除生效。
改名目标已存在、`renameFrom` 指向不存在字段等情况都会报错或降级为新增并写 warning。

**布局与子表**

- 最小入参支持 `layoutColumns`（1–3，默认 1）。PC 端按列分组，移动端固定单列。
  实测 `layoutColumns=2`：`layout` 一个容器两个子项，`layoutMobile` 两个单列容器。
- `grids` / `subForms` / `gridFields` 非空时直接报 `UNSUPPORTED_SUBFORM`，不再静默忽略。

**事件与校验**

业务字段 id 每次展开都会重新生成，基线 `event` 里的旧 id 会悬空。apply 现在显式清空
`formConfig.event` 与 `validate`；基线原来有内容时在 warnings 里提示
「事件/校验规则未参与最小入参，已清空；如需保留请在设计器配置」。

**apply 的安全与并发**

- 应用白名单：系统属性 `mcp.apply.allowedApps` 或环境变量 `MCP_APPLY_ALLOWED_APPS`，
  逗号分隔，`*` 表示全部；未配置时保持兼容（允许全部）。不在白名单报 `APP_NOT_ALLOWED`。
- 计划级锁：同一 `planId` 同时只允许一个 apply，冲突报 `PLAN_BUSY`。
  当前是单节点 `Semaphore(1)`；多节点部署需要数据库行锁或分布式锁。

**发布版工具定义同步**

`SEED_MODELING_TOOLS` 原来只新增、不更新。现在会按 `BINDID + ACTION_CODE` 查重：

- 定义有变化 → 更新并计入 `updated`；无变化 → `skipped`；
- `INPUT_SCHEMA` 是大文本，`SDK.getBOAPI().update` 必须带 `bindId` + `processDefId`，
  否则报「请设置bindId、processDefId属性」。

同步后重新 `publish` 重算校验和。实测：
- 第一次 `updated=["model.plan","model.apply"]`，checksum `10072d61…`；
- 移除 `model.apply` 输入里的 `mode` 后 `updated=["model.apply"]`，checksum `db1063f3…`；
- 能力清单里 `model.plan` 不再有 `mode`，`model.apply` 入参只剩 `planId`/`confirmToken`，
  描述为「按计划写入或删除 FORM/BO」。

### 6.10 子表（grid）MVP 实测（7.1 GA）

参考表单：`70d524e3-9ffa-46ca-af9f-6c6b78de26a2`（应用
`com.awspaas.user.apps.way.demo`，分类 `测试模型`），三张 BO：
父表 `BO_EU_WAY_DEMO_TEST1`、主表子表 `BO_EU_1773392993784`、
嵌套子表 `BO_EU_1781771632818`。

**结构要点**

- 主表子表在 `formConfig.grids[]`，`id` 就是 formItemId（实测
  `e016690d-a19f-436f-af5c-73fee122c392`），`parentFormItemId=""`。
- 嵌套子表在 `formConfig.fieldGrids{}`，键是嵌套 grid 的 id，
  `parentFormItemId` 指向外层 grid 的 id；它不出现在 `fields` 或外层
  `columnModel` 里。
- `gridHasMap` 以 grid formItemId 为键；`layout` 里的子表项是
  `{componentId:"AWSUI.AjaxTable", numPart:1, uiStructure:"grid", id:<gridId>}`，
  没有 `fieldName`。
- `gridSetting` 是 34 键结构，缺失会让设计器 500，必须从模板克隆。

**MVP 范围**

最小入参新增 `grids`，支持多个主表子表：

```jsonc
"grids": [{
  "title": "明细",
  "boModelId": "8603bfac-9225-4806-bcec-a841bcdff34e",
  "templateFormId": "70d524e3-9ffa-46ca-af9f-6c6b78de26a2",
  "fields": [
    {"name": "F_HILYK6VB", "title": "单行文本", "component": "Text"}
  ]
}]
```

展开规则：克隆 `templateFormId` 的 `grids[0]`（保留 `gridSetting`/`pageModel`/
`pageLimit`/`hiddenHead`），替换 `id`、`boDefId/boDefName/boTitle`、`parentFormItemId=""`；
`columnModel` = 模板系统列 + 按子表 BO 字段重建的业务列（带 `boItemId`）；
`displayPolicy` 按新列重建；`layout` 追加 grid 子项；`gridHasMap` 增加条目；
`indexs` 增加子表 boDefId。嵌套 `fieldGrids` 不复制。

**实测**：`model.apply` 返回 `APPLIED`、无 errors；回读 `grids=1`、
`columnModel=11`（8 系统 + 3 业务）、`layout` 中 grid id 正确。测试表单已删除。

**子表 BO 自动创建**：不给 `boModelId`、只给完整 `boName`（BO_/VIEW_ 开头）时，apply 生成新 UUID，平台随表单保存自动创建子表 BO。实测 `BO_EU_MCP_GRID_AUTO3` 建出 TEXT(64) 与 NUMBER(128) 两列；组件到字段类型的映射已生效。

**嵌套子表**：外层 grid 的 `FieldTable` 列通过 `componentSetting.gridConfigRefId` 指向嵌套 BO；嵌套 grid 放在 `formConfig.fieldGrids[<嵌套gridId>]`，`parentFormItemId` 为外层 grid id。最小入参在 `grids[].fields[]` 上挂 `nestedGrid` 即可生成；已实测外层 `BO_EU_MCP_GRID_NEST1`、嵌套 `BO_EU_MCP_GRID_NEST2`，host 列 `AWSUI.FieldTable` 的 `gridConfigRefId` 正确。

**多子表实测**：两张主表子表 `BO_EU_MCP_GRID_MULTI1` / `BO_EU_MCP_GRID_MULTI2`，分别建出 TEXT / NUMBER 列，`layout` 两个 grid 子项，回读 `grids=2`。

**子表列级配置（2026-11-06 实测）**

`grids[]` 支持 `pageLimit`、`summaryControl`、`gridSetting` 覆盖；字段支持
`columnWidth`/`width` 与 `align`。实测创建表单 `MCP Grid 选项验证表单2`
（父 BO `BO_EU_MCP_GRID_OPT2`，子 BO `BO_EU_MCP_GRID_OPT2_CHILD`）后回读：

- `pageLimit=25`、`summaryControl=["G_AMOUNT"]`、`gridSetting.showIndex=false`/
  `showCheckbox=true`、列宽 `200/90`、对齐 `left/right` 均按入参保留；
- `hiddenHead=true` **没有保留**，回读仍是 `false`。平台保存字节码确实会读
  `grids[].hiddenHead` 并调 `FormItemModel.setHiddenHead`，但 7.1 GA 新建表单的
  回读值仍为 false，不能依赖该字段；
- `pageModel` 由平台按 `pageLimit` 重算：传 `{"curPage":2,"limit":50}`，回读
  `{"curPage":1,"limit":25}`。因此 `pageModel` 只作为透传/占位，不要把它当稳定输入。

测试表单与父子 BO 均已删除。遇到 `hiddenHead=true` 或显式 `pageModel` 时，apply
会在 warnings 里提示以回读为准。

**子表列的增量增删改（2026-11-06 实测支持）**

UPDATE 时不再重建子表，而是复用同一个 grid formItemId 原地更新：

- `ModelApplyService` 按 `boDefId`/`boDefName` 从基线 `formConfig.grids`（或 `fieldGrids`）
  匹配同名子表，挂到 spec 的 `_existingGrid`，并递归处理 `nestedGrid`；
- `FormDefineBuilder.buildGrid` 以基线 grid 为基准：复用其 `id` 和系统列；业务列按
  `fieldName` upsert，命中就保留原列 `id`/`boItemId`/`componentSetting`，只覆盖
  标题/类型/长度/列宽/对齐；未列出的列不写回 `columnModel`；
- 平台随保存删除未出现的子表 BO 列。全程只用 `CONSOLE_M_FORM_DESIGNER_SAVE` +
  已有 formDefId，不新增 cmd。

实测：CREATE 子表（`L_NAME`/`L_AMOUNT`）后 UPDATE 改为 `L_NAME`（改名「名称改」、列宽
260）+ 新增 `L_NOTE`、移除 `L_AMOUNT`。回读 `grid id` 不变，`L_NAME` 列 id 保留，
子表 BO 列变为 `[L_NAME, L_NOTE]`；apply 返回 `APPLIED`，warning 记录
「复用 grid id，保留 2 列，移除 1 列」。测试表单与父子 BO 已删除。

### 6.11 Form/BO 联合计划（协议 §3.1）

`model.plan` 对 FORM 额外返回 `joint`，把关联 BO 的基线、目标和差异放进同一份计划：

```jsonc
"joint": {
  "baseSnapshots": [
    {"modelType":"FORM","modelId":"…","version":"…","checksum":"…"},
    {"modelType":"BO","modelId":"…","version":"…","checksum":"…"}
  ],
  "desiredSnapshots": [
    {"modelType":"FORM","name":"请假申请单"},
    {"modelType":"BO","name":"BO_LEAVE_APPLY","modelId":"…","checksum":"…","operation":"CREATE|UPDATE"}
  ],
  "changes": [
    {"modelType":"FORM","path":"items[APPLICANT].title","operation":"replace","from":"申请人","to":"申请人姓名"},
    {"modelType":"BO","path":"items[name=APPLICANT].title","operation":"replace", "...":"..."}
  ],
  "references": [{
    "from":{"modelType":"FORM","name":"请假申请单"},
    "to":{"modelType":"BO","name":"BO_LEAVE_APPLY"},
    "path":"formConfig.boDefId",
    "jointSaveRequired":true,
    "deleteImpact":"删除表单不会自动删除绑定 BO，需要单独生成 BO 删除计划"
  }],
  "impact": {"cacheRefreshRequired":true,"boStructureChange":true,"boOperation":"UPDATE"}
}
```

**字段差异的基线怎么取**

FORM 派生快照（`model.discover`）只有一个主表单项，`fieldLabel` 的键是控件 UUID 而不是字段名，
且计划链路里读到的 `layout` 可能被污染。因此 FORM 侧字段差异**以关联 BO 的基线 items 为基准**
（§3 已说明 6.4 GA–7.x 是表单驱动 BO，业务字段一一对应）。`baseSnapshots` 同时带 FORM 与 BO，
`model.discover` 仍是平台真实模型，两者不要混用。

**变更路径**

FORM 用 `items[<字段名>]` / `items[<字段名>].title`；BO 用 `items[name=<字段名>]`。
路径只用于审阅和计划解释，服务端不会把它拼成列名或内部调用。

**实测（2026-11-07）**

CREATE（`E_NAME`/`E_OLD`）后 UPDATE（改名 `E_NAME`→「名称改」、新增 `E_NEW`、删除 `E_OLD`）：

```
FORM changes: items[E_NAME].title replace 名称→名称改
              items[E_NEW] add
              items[E_OLD] remove
joint BO:     items[name=E_NAME].title replace
              items[name=E_NEW] add
requiresConfirmation: true
```

**实现要点**

- `ModelInputExpander.isMinimal` 必须同时接受 `JSONObject` 与普通 `Map`：计划链路传入的是
  `normalizeDesired` 产出的 `LinkedHashMap`，只认 `JSONObject` 会让展开被静默跳过。
- `ModelPlanService.formFieldChanges` 取 BO 基线后调用纯函数 `diffFormFields`；
  `boDesiredContent` 委托纯函数 `boDesiredContentOf`。两者由 `ModelJointPlanTest` 覆盖。
- `joint` 会随 `model.plan` 的返回值和 `getPlan`（持久化计划）一起返回。

---

## 7. 流程建模

> **状态**：命令清单与参数名来自 7.1 GA 反编译（`aws-bpmn-modeler-7.1.GA.jar`，`@Mapping`
> 注解值 + `LocalVariableTable`）。参数语义与 `define` 结构已定位到实现方法，
> 但**尚未在实库跑通闭环**，本章标注为「反编译」的条目都需要实测确认后才能当契约使用。
> 实测结果补在 §7.9。

流程命令分散在**三个** Controller 里，共 96 条：

| Controller | 职责 | 典型命令 |
|---|---|---|
| `ProcessBPMNDesignerController` | 画布设计器：读 `define`、保存、校验、检出 | `DEFINE_DATA_JSON`、`SAVE`、`VALIDATE`、`CHECKOUT_*` |
| `ProcessDesignController` | 流程列表与节点属性面板 | `DEF_CREATE_PAGE`、`REMOVE`、`USERTASK_*`、`EXCLUSIVEGATEWAY_*`、`VERSION_MANAGER_*` |
| `ProcessDesignerController` | 属性页保存、数据触发器、自动布局 | `PROPERTIES_SAVE_JSON`、`DATATRIGGER_SAVE`、`AUTO_GRAPHIC_LAYOUT` |

流程建模和 BO/表单不是一条路：BO 与表单都是「完整定义 JSON 一次保存」，流程的
`define` 是**画布 JSON**，由 `JsonToBpmn` 转成 BPMN 2.0 文件落盘。读写各走不同的表示。

### 7.1 四种表示，别混用

| 表示 | 来源 | 用途 |
|---|---|---|
| **BPMN XML** | `RepositoryAPI.getBPMN` / `CONSOLE_M_PROCESS_DESIGNER_VIEW_BPMN_DATA_XML` | 现存 `model.discover` 用的就是这个。适合只读比对，**不能直接回写** |
| **画布 JSON（`define`）** | `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON` | 设计器真正编辑的对象，`SAVE` 接受它 |
| **结构视图 JSON** | `BPMNJSONUtil.transferDefine2Structure` | `{nodes, edges, pool, lanes, processInfo}`，是画布的简化投影，供列表/预览用，**不是保存载荷** |
| **引擎模型对象** | `ProcessDefinition` 及节点类 | `ProcessDefCache` 里的只读对象，**不能直接写** |

`define` 的顶层键（`JsonToBpmn` 常量，反编译）：

```jsonc
{
  "Definitions": { … },          // BPMN 根，含 process
  "processProperties": { … },    // 流程属性（名称、分类、管理员、版本策略…）
  "page": { "width":…, "height":…, "gridSize":…, "showGrid":…,
            "backgroundColor":…, "horizontalPool":…, "verticalPool":… },
  "appId": "…", "processDefId": "…", "processDefVersionId": "…",
  "processGroupId": "…", "processGroupName": "…", "processName": "…", "categoryName": "…",
  "versionId": "…", "versionNo": 1, "minorVersion": 0, "versionStatus": "…",
  "structureUpdateTime": "…", "supportDesignerSaveTemp": true, "supportMajorMinorVersion": true
}
```

### 7.2 读取（反编译）

| cmd | 参数 | 返回 |
|---|---|---|
| `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON` | `appId`,`processDefId`,`operateType` | 画布 JSON，即 `define` |
| `CONSOLE_M_PROCESS_DESIGNER_VIEW_BPMN_DATA_XML` | `processDefId`,`define` | BPMN XML 文本 |
| `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_PAGE_JSON` | `appId`,`processDefId`,`elementId`,`operateType`,`extendParamJson`,`propertyType`,`schemeId`,`activeTabId` | 单节点属性面板 |
| `CONSOLE_M_PROCESS_DESIGNER_PARENTUSERTASK_DATA_JSON` | `appId`,`processDefId` | 用户任务清单（父节点关系） |
| `CONSOLE_M_PROCESS_DESIGNER_TABLE_MODE_DATA` | `appId`,`processDefId`,`start`,`limit`,`filter` | 表格模式节点列表 |
| `CONSOLE_M_PROCESS_DESIGNER_PNG_URL_QUERY` | `appId`,`processDefId`,`versionId`,`isVue` | 流程图图片地址 |
| `CONSOLE_M_PROCESS_GET_PROCESS_MODEL_BY_MODELID` | `appId`,`processDefId`,`formId` | 流程模型摘要 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_DATA_JSON_PLUS` | `appId`,`processDefId` | 版本列表（Vue） |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_VERSIONS_DATA_JSON` | `appId`,`processDefId` | 历史版本 |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_DEFINE_DATA_JSON` | `appId`,`processDefId`,`versionNo` | 某个历史版本的 `define` |

`operateType` 与 `op` 取值一致（见 §7.4）。

**读 `define` 会写检出文件**：`ProcessBPMNDesignerWeb.getDefine` 调
`DesignerFileUtil.createOrUpdateCheckFile(processDefId, uid, clientIP)`，相当于「打开设计器」。
只读场景应先确认这不会干扰他人的检出状态（`GET_CHECKOUT_INFO` 可查）。

### 7.3 校验（反编译）

| cmd | 参数 | 说明 |
|---|---|---|
| `CONSOLE_M_PROCESS_DESIGNER_VALIDATE` | `appId`,`processDefId`,`define` | 保存前整图校验，对应 `BPMNIO.validateBPMNFile` |
| `CONSOLE_M_PROCESS_DESIGNER_REMOVE_NODE_CHECK` | `appId`,`processDefId`,`elementId`,`nodeType` | 删节点前的引用检查（有实例？被调用？） |
| `CONSOLE_M_PROCESS_CHECK_ELEMENT_INSTANCE` | `appId`,`elementId`,`elementType` | 元素是否有运行实例 |
| `CONSOLE_M_PROCESS_RUNTIMECLASS_VALIDATE` | `appId`,`rtType`,`className` | 事件监听器类名校验 |
| `CONSOLE_M_PROCESS_SERVICETASK_RUNTIMECLASS_VALIDATE` | `appId`,`rtType`,`className` | ServiceTask 类名校验 |

`VALIDATE` 是**流程侧唯一可安全自动调用的写前检查**，语义与 BO/表单的
`model.validate` 对应：通过≠已保存。

### 7.4 写入（反编译）

| cmd | 参数 | 作用 |
|---|---|---|
| `CONSOLE_M_PROCESS_DESIGNER_SAVE` | `appId`,`processDefId`,`op`,`define`,`message`,`oldDataTrigger`,`saveTemp`,`isAjax` | **唯一写入口**，整图保存 |
| `CONSOLE_M_PROCESS_UPLOADXML_SAVE` | `appId`,`workFlowStyle` | 从上传的 XML 导入流程 |
| `CONSOLE_M_PROCESS_DESIGNER_CHECKOUT_STATE_UPDATE` | `appId`,`processDefId`,`state` | 检出/释放锁 |
| `CONSOLE_M_PROCESS_DESIGNER_REMARK_UPDATE` | `appId`,`processDefId`,`versionId`,`remark` | 版本备注 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_PUBLISH` | `processDefId`,`isVue` | **发布**流程版本 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_REMOVE` | `appId`,`processDefId`,`currentProcessDefId` | 删除某个版本 |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_RESTORE_VERSION` | `appId`,`processDefId`,`operateType` | 回滚到历史版本 |
| `CONSOLE_M_PROCESS_REMOVE` | `appId`,`groupId` | 删除流程（注意：参数是 `groupId`，容易被误当成 `processDefId`） |

**`SAVE` 的链路**（`ProcessBPMNDesignerWeb.save`）：

```java
BPMNIO.saveJsonToBPMNFile(me, appId, processDefId, op, define, isAjax, message, saveTemp);
// 内部：new JsonToBpmn(me, processDefId, operateType).jsonToBPMNFile(...)
//      → 写 BPMN 文件 + 刷新 ProcessDefCache
```

**`op` 取值**（`JsonToBpmn` / `ProcessBPMNDesignerWeb` 常量）：

| op | 含义 |
|---|---|
| `new` | 新建整图 |
| `edit` | 编辑保存 |
| `edit\|<versionId>` | 6.3GA 保存已有版本，`processDefId` 和 `define.uuid` 另传具体版本 ID |
| `newversion\|<versionId>\|<已有最大版本号>` | 6.3GA 基于选中版本创建下一版，先取新底稿再保存 |
| `update` | 从属性面板派生保存 |
| `validate` | 只校验不写 |

`saveTemp` = 设计器「暂存」，不产生正式版本。`message` 是保存备注，
`oldDataTrigger` 用于保留旧的数据触发器配置。

**返回**形如 `{"result":"ok","data":{…}}`；`ProcessBPMNDesignerWeb.save` 里对返回的
`result` 判 `failure`，并对 `newversion|…` 前缀做解析（版本区间判断）。失败时
`result=failure`，原因在返回体中。

### 7.5 节点级属性配置（反编译）

流程的节点属性**不在 `define` 一次写全**：`define` 保存结构与连线，节点上的
参与者路由、表单绑定、按钮、通知等由**独立 cmd** 写。这是与 BO/表单最大的结构差异，
也是流程 `apply` 必须分段执行、且要支持 `PARTIAL` 状态的根本原因。

| 能力 | cmd | 关键参数 |
|---|---|---|
| **属性页通用保存** | `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_SAVE_JSON` | `params`,`appId`,`processDefId`,`elementId`,`operateType`,`extendParamJson`,`propertyType`,`schemeId`,`activeTabId` |
| 属性页通用读取 | `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_PAGE_JSON` | 同上 |
| 绑定表单 | `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_BINDFORM_SAVE` | `processDefId`,`elementId`,`formIdList` |
| 绑定字段 | `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_BINDFIELD_SAVE` | `formDefId`,`boPorpertyStr`,`formSets` |
| 参与者路由 | `CONSOLE_M_PROCESS_USERTASK_SETTINGROUTEREF_SAVE` | `processDefId`,`elementId`,`selectRouteType`,`OPT`,`transferRestriction`,`index`,`tempRouteRef`,`sourceId` |
| 路由候选（组织） | `CONSOLE_M_PROCESS_USERTASK_SETTINGROUTEREF_ROLEGROUP_DATA_JSON` | `requestType`,`param1`,`param2`,`param3` |
| 默认属性 | `CONSOLE_M_PROCESS_USERTASK_DEFAULT_PROPERTIES_JSON` | `userTaskDefId`,`formSets` |
| 首节点默认值 | `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FIRSTNODE_INITDEFAULTPROPERTY` | `awsPropertiesJson` |
| 按钮 | `CONSOLE_M_PROCESS_USERTASK_BUTTON_SAVE` | 无具名参数（走 `RequestParams`） |
| 按钮默认顺序 | `CONSOLE_M_PROCESS_USERTASK_BUTTONS_DEFAULT_ORDER` | 无具名参数 |
| 审核菜单 | `CONSOLE_M_PROCESS_USERTASK_AUDITMENUS_PAGE` / `_ARRORUP` / `_ARRORDOWN` / `_REMOVE` | `idList`,`processDefId`,`auditSets` |
| 通知消息 | `CONSOLE_M_PROCESS_USERTASK_MESSAGE_CREATE_JSON` | `processDefId`,`notifyPolicy`,`userTaskList`,`notifyPolicyObj` |
| 常量 | `CONSOLE_M_PROCESS_USERTASK_CONST_CREATE_DATA_JSON` | `processDefId`,`elementId`,`extendParamJson`,`isVue` |
| 复制到其它节点 | `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_COPYTOALL_SAVE` | `userTaskDefIds`,`formSets`,`formImps`,`buttons`,`routeTxt`… |
| 排他网关条件 | `CONSOLE_M_PROCESS_EXCLUSIVEGATEWAY_DATA_JSON` | `processDefId`,`elementId`,`type`,`extJson` |
| ServiceTask 服务 | `CONSOLE_M_PROCESS_SERVICE_MAPPING` | `elementId`,`optSetting`,`extendParamJson`,`isVue` |
| 调用活动映射 | `CONSOLE_M_PROCESS_CALLACTIVITY_MAPPING_JSON` | `processDefId`,`elementId`,`subProcessId`,`serviceLocation` |
| 子流程候选 | `CONSOLE_M_PROCESS_CALLACTIVITY_SUBPROCESS_DATA` | `appId`,`serviceLocation` |
| 数据触发器 | `CONSOLE_M_PROCESS_DATATRIGGER_SAVE` | `processDefId`,`dataTrigger` |
| 读数据触发器 | `CONSOLE_M_PROCESS_DATATRIGGER_GETJSON` | `processDefId`,`dataTriggerId` |

> `elementId` 是 `define` 里节点的 `id`。**先保存 `define` 拿到稳定节点 id，再逐节点配属性**，
> 顺序反了会写到不存在的节点上。

### 7.6 流程生命周期（反编译）

| 阶段 | cmd | 参数 |
|---|---|---|
| 列分组 | `CONSOLE_M_PROCESS_DEF_GET_PROCESS_GROUP_LIST` | `appId`,`categoryName` |
| 分类 | `CONSOLE_M_PROCESS_DEF_CATEGORY_JSON` | `appId`,`categoryName` |
| 新建页 | `CONSOLE_M_PROCESS_DEF_CREATE_PAGE` | `appId`,`categoryName`,`processGroupId` |
| 移动 | `CONSOLE_M_PROCESS_DEF_MOVE_SAVE` | `sourceAppId`,`targetAppId`,`processDefId`,`newGroupId`,`newGroup`,`categoryName` |
| 改分组名 | `CONSOLE_M_PROCESS_GROUPNAME_SAVE` | `appId`,`processGroupId`,`newName` |
| 复制流程 | `CONSOLE_M_PROCESS_DESIGNER_COPY_PROCESSDEF` | `appId`,`sourceProcessDefId`,`newFlowName`,`newProcessGroupId`,`newGroupName`,`categoryName`,`managed` |
| 删除 | `CONSOLE_M_PROCESS_REMOVE` | `appId`,`groupId` |
| 下载 XML | `CONSOLE_M_PROCESS_DOWNLOADXML_DATA_JSON` | `appId`,`workFlowId` |
| 导入 XML | `CONSOLE_M_PROCESS_UPLOADXML_SAVE` | `appId`,`workFlowStyle` |
| **自动布局** | `CONSOLE_M_PROCESS_AUTO_GRAPHIC_LAYOUT` | `define`,`direction` |
| 流程首页 | `CONSOLE_M_PROCESS_DESIGNER_HOME` | `appId`,`processDefId`,`categoryName`,`processGroupId`,`processGroupName`,`extendJson` |

**`AUTO_GRAPHIC_LAYOUT` 对 Agent 生成流程很关键**：它只吃 `define`（不落库），
返回排好版的 `define`。Agent 可以只生成「节点 + 连线」的拓扑，把坐标 `x/y/w/h` 交给平台算。

`direction` 取 `vertical` 或 `horizontal`，决定主干走向（实测包围盒差异显著：
同一流程 `vertical` 得 356×866、`horizontal` 得 1144×328）。

⚠️ **但它有一个重要限制**：**无泳道的流程**，布局后连线锚点会同步更新（实测 12/12 正确）；
**带泳道的流程**，节点被重排但**连线锚点停在旧坐标**，导致连线斜穿画布。
所以有泳道时布局后必须逐个校验锚点。详见
[流程布局规范.md](./流程/流程布局规范.md) §4。

布局方向的选取规则（短流程横向、长流程竖向、长流程不用泳道）见同一文档 §1–§3。

**新建流程的正确路径（✅ 已实测）**：`DEF_CREATE_PAGE` 只出 HTML 表单页，不是写入命令。
实际创建分两步：

1. `CONSOLE_M_PROCESS_GET_DEFAULT_PROCESS_NODE` 生成**合法的骨架 `define`**；
2. 改 `uuid`、设独立的 `processGroupId`、设 `processGroupName` 后，
   用全新 `processDefId` + `op=new` 调 `SAVE`。

⚠️ **第 2 步的 `processGroupId` 必须自己生成**：骨架对此参数返回**固定值**
（同一应用下所有调用都一样），照搬会让新流程并入已有分组，删除时连带受害。
详见 §7.9.1。

与表单「新 UUID + 缓存未命中即新建」同一模式（对照 §2.5）。详见 §7.9 B。

### 7.7 与 BO/表单建模的关键差异

| 维度 | BO / 表单 | 流程 |
|---|---|---|
| 保存单位 | 一次完整 JSON | `define`（结构）+ N 个节点属性 cmd |
| 稳定 ID | 字段名 / 控件 UUID | 节点 `id`（`elementId`） |
| 读回格式 | 与保存格式相同 | 读是画布 JSON，落盘是 BPMN XML |
| 发布 | 无发布状态 | **有**：`VERSION_MANAGER_PUBLISH`，且流程是版本化模型 |
| 联合保存 | Form 连带 BO | 流程连带表单引用、子流程引用、事件类 |
| 风险点 | 保存即改物理表 | 保存即改运行中的流程图，**可能影响在跑实例** |

流程有真正的 `PUBLISH`，所以 `模型规格协议.md` 里那条「FORM/BO 没有发布状态」的结论
**不能套用到 PROCESS**。`ModelApplyResult.status` 的 `PUBLISHED` 对流程是可达状态。

### 7.8 对 MCP 建模工具的直接影响

1. **`model.apply` 现在拒绝 PROCESS**（`APPLY_UNSUPPORTED_MODEL_TYPE`），需要新增分支。
2. **`model.discover` 对 PROCESS 用的是 BPMN XML**，与 `SAVE` 接受的 `define` 不是同一表示。
   要实现 apply，必须先把 discover 切到 `DEFINE_DATA_JSON`，或同时返回两种表示。
   `checksum` 的计算基准要跟着改，否则基线校验会永远不匹配。
3. **`model.plan` 的差异引擎要改**：现在对 PROCESS 只校验「目标是含 `<` 的字符串」。
   改为 `define` 直传后，目标内容是 JSON，可以复用现有 `diffService` 的路径比对，
   但要注意 `CallActivityModel.extension` 与 `ActivityModel.extendProperty` 是**串里的结构**，
   按平铺字段比会产生伪差异。
4. **`ApplyLocks` 的粒度要扩到 `processDefId`**——同一流程并发保存会互相覆盖。
5. **发布是独立动作**：`mode=DRAFT` 时只 `SAVE` + `saveTemp=true`，`mode=PUBLISH`
   才调 `VERSION_MANAGER_PUBLISH`。这比表单侧更接近协议 §3.7 的原意。
6. **运行实例影响检查**：删除/改节点前应调 `CHECK_ELEMENT_INSTANCE` 与
   `REMOVE_NODE_CHECK`，把结果放进 `impact.runningInstances`。

### 7.8.1 选定方案：`define` 全量直传

流程建模对 Agent 暴露**完整 `define`**，由 Agent 生成整份画布 JSON，服务端不做最小入参展开。
这与 BO/表单的「最小入参 → 服务端补齐」相反，取舍如下。

**为什么可以这样**

`define` 本身就是设计器的稳定编辑对象，`SAVE` 直接吃它，中间没有第二套转换契约
（BO/表单那边之所以要补齐，是因为设计器载荷有 30 多个键、大量可从基线克隆的默认值；
`define` 没有这层负担）。

**节点属性就在 `define` 里，且随 `SAVE` 一并落盘（✅ 已实测）**

每个节点的 `dataAttributes[]` 里有一项 `name="AWSProperties"`，其 `value` 是
**URL 编码的 JSON 字符串**（解码后约 115 个键）。`formSets`（表单绑定）、
`potentialOwnerId`（参与者）、`buttons`、`routeTxt`、`timeDuration` 等全在里面。

实测：改 `AWSProperties` 后用 `op=edit` 保存，回读确认属性全部落盘，
`formSets` 连同 `boPropertys` 字段级权限完整保留。

⇒ **`apply` 可以退化成一次 `SAVE`**。逐节点 cmd 只在「不改结构、只改某个节点属性」时才有优势。

**三条必须记住的写入规则**（均已实测）：

| 规则 | 说明 |
|---|---|
| `AWSProperties.value` 必须 URL 编码 | 且 JSON 用**紧凑格式**（无空格） |
| 中文按平台的 `%uXXXX` 格式写 | 实测 `humanPerformerName` 存的是 `%u4EFB%u610F%u6307%u5B9A`（「任意指定」）。直接写 UTF-8 会变成双重编码乱码 |
| 部分字段会被平台重新推导 | 写 `humanPerformerName="admin"` 后回读变成 `obj_xxx` 形式的 ID。**类型字段不能塞显示名** |

**四条配套约束**

| 约束 | 原因 | 做法 |
|---|---|---|
| **不要手工拼 `define`** | 手工连线会被丢弃（见 §7.9 B） | 用 `GET_DEFAULT_PROCESS_NODE` 拿平台骨架，或在真实 `define` 上改 |
| **坐标交给平台** | Agent 编 `x/y/w/h` 必然重叠穿模 | 先调 `AUTO_GRAPHIC_LAYOUT` 再 `SAVE`；带泳道时需校验锚点，见 [流程布局规范](./流程/流程布局规范.md) |
| **`VALIDATE` 不可省** | 直传没有人替你兜结构错误 | `plan` 不通过就不许 `apply` |
| **回读用 `define` 不用 BPMN，也不用 `model.list`** | 两种表示不能互比；`model.list` 有缓存 | `verify` 走 `DEFINE_DATA_JSON` |

### 7.9 实测（2026-11-09，7.1 GA 跑通闭环）

以下结论均在实库验证，**可当契约使用**。环境：`awsinst7` 7.1 GA，
应用 `com.awspaas.user.apps.tools.mcpserver`，SID 走
`conf/mcp-sid-bootstrap.properties` 的 `uid=<service-account>`、`sessionScope=A`。

**A. 方案形态（已定论）**

- ✅ **`define` 包含节点属性，且 `SAVE` 一并落盘** ⇒ **`apply` 是一次 `SAVE`**
- ✅ `define` 顶层键：`processName`、`elements`、`processDocument`、`processProperties`、`page`、`uuid`
- ✅ `processProperties` 是 **JSON 字符串**（不是对象）
- ✅ `elements` 是 **dict**（key 为节点 id，不是数组）
- ✅ `SAVE` 用 `op=new` + 全新 `processDefId` 即可创建流程，**无需先建壳**
- ✅ 成功返回 `data.result="success"`，带 `processShowTitle`（如 `MCP流程探针C v1.0(设计)`）

**B. 关键实测：新建流程的正确路径**

⚠️ **不能手工拼 `define`。** 手工构造的节点和连线能通过结构校验，
但 `AUTO_GRAPHIC_LAYOUT` 会丢弃不合法连线，`SAVE` 随后报：

```
ERROR0050 画布中至少有一条线
ERROR0110 开始事件有且仅有一条出线
ERROR0140 结束事件必须有一条进线
ERROR0500 活动节点必须有一条入线和一条出线
```

**正确做法**：先用 `CONSOLE_M_PROCESS_GET_DEFAULT_PROCESS_NODE` 让平台生成骨架
（参数 `sourceAppId`、`sourceProcessDefId`、`processDefId`、`processName`、`appId`、`formDefId`），
返回**完整合法的 `define`**（实测 13 个元素：`startEvent`、3×`userTask`、`endEvent`、
4×`linker`、`verticalLane`×3、`verticalPool`）。

保存前必须改三处，缺一不可：

| 字段 | 改成 | 不改的后果 |
|---|---|---|
| `uuid` 与请求的 `processDefId` | 同一个全新生成的 id | — |
| `processGroupId` | **独立生成的新值** | 并入已有分组，删除时连带受害（§7.9.1） |
| `processGroupName` | 流程自己的名称 | 分组名与实际流程不符 |

> 骨架自带的泳道是 `verticalLane`（竖向分栏）。**长流程建议整块删掉泳道元素**，
> 否则节点被约束在窄列里；取舍见 [流程布局规范.md](./流程/流程布局规范.md) §3。

**C. 保存返回体结构**

```jsonc
{"result":"ok","data":{
  "result":"success",                    // 或 "failure"
  "jsonList":[ {...} ],                  // failure 时的结构化错误数组
  "processShowTitle":"MCP流程探针C v1.0(设计)",
  "processGroupId":"obj_…",
  "hasSelfStartPermission":true, "isStartPermission":false,
  "checkOutUser":"admin",
  "processProperties":{ ... }            // 保存后的完整流程属性
}}
```

失败时 `jsonList[]` 每项含 `errorCode`、`errorText`、`errorMes`、`id`（节点 id）。
`errorMes` 里带 `BPMNBiz.selectElement('<id>')`，**可直接定位到出错节点**，对 Agent 纠错很有用。

**D. `op` 取值（已确认）**

| op | 实测行为 |
|---|---|
| `new` | 新建。传全新 `processDefId`，保存后 `versionNo` 变 1 |
| `edit` | 编辑保存。成功，属性一并落盘 |
| `update` | 从属性面板派生（未细测） |
| `validate` | 只校验不写（实际用 `VALIDATE` 命令更直接） |

`saveTemp=true` 实测返回 `success`，标题仍是 `(设计)`，**不产生新版本**。

**E. 生命周期（已确认）**

- ✅ **发布**：`VERSION_MANAGER_PUBLISH`（`processDefId`、`isVue=true`）返回
  `{"msg":"流程发布成功","result":"ok"}`。发布后版本列表出现
  `newVersionStatus="运行"` 且 `releaseTime` 有值；未发布条目仍是 `(设计)`
- ✅ **删除**：`CONSOLE_M_PROCESS_REMOVE`（`appId` + **`groupId`**）。
  删除后 `DEFINE_DATA_JSON` 返回 `ERROR0020:流程定义文件不存在`
- ❌ **不能删组内唯一的版本**：`VERSION_MANAGER_REMOVE` 返回「第一个版本不允许删除」。
  实测绕法：先用 `SAVE` 造出第二个版本，再删目标版本即可成功（删完版本数归 0，文件消失）
- 🔴 **`PROCESS_REMOVE` 删的是整个流程组，会波及无关流程 —— 已造成事故**
  参数名叫 `groupId` 不是笔误：它按**分组**删除，组内所有流程一起没。
  实测事故经过与后果见 §7.9.1，**用这个命令前必须先确认 `groupId` 归属，且绝不要跨流程复用 `groupId`**

**F. 缓存行为（重要，会误导校验）**

⚠️ **删除流程后 `ProcessDefCache` 不立即失效。** 实测删除后：
`DEFINE_DATA_JSON` 已报 `ERROR0020`、版本管理器 `totalRecords=0`，
但 `model.list` **仍返回该流程**（且 `count` 多 1）。

⇒ 做 verify 时**不要用 `model.list` 判断删除是否成功**，用 `DEFINE_DATA_JSON` 或版本管理器。
也说明 `SAVE`/`REMOVE` **不会**主动刷新 `ProcessDefCache`。

**缓存重载的可用方式（Java 侧）**

模型缓存的重载有两个同名方法，行为相反，必须用带参形式：

| 调用 | 结果 |
|---|---|
| `ProcessDefCache.getInstance().reload()` | ❌ 抛出 `AWSForbiddenException`：「模型类不支持reload()方法，请调用loadOfApp(AppContext)方法重新加载」 |
| `ProcessDefCache.getInstance().reload(true)` | ✅ 真正执行重载；`true` 表示同时向集群其它节点广播 `INIT` |

根因是方法解析：`reload()` 被 `XModelCacheAbst` 覆盖成"禁止调用"，
而 `reload(boolean)` 继承自祖先类 `Cache`，才是有效实现。
`FormCache` / `BOCache` 同样适用这个规则。

⚠️ **不要把这个能力包成 MCP 工具或 cmd 暴露出去。**
实测把 `reload(true)` 包成运维 cmd 后，调用它会让**依赖该缓存的其它功能短暂不可用**
（`doReload` 内部是 `CacheManager.load()` 新建实例 + `destroy(false)` 销毁旧实例，
而调用方仍持有旧引用）。本次实测中它导致工具定义的**大文本字段一度读空**，
需等应用重载后才恢复。需要重载时，在 Java 侧按需调用即可。

**G. 命令可用性实测**

| cmd | 结果 |
|---|---|
| `DEFINE_DATA_JSON` | ✅ 返回完整 `define` |
| `VIEW_BPMN_DATA_XML` | ✅ 返回 BPMN XML（32KB，带 `aws:signature`） |
| `AUTO_GRAPHIC_LAYOUT` | ✅ 返回重排后的 `define` |
| `VALIDATE` | ✅ `{"msg":"文件校验成功","result":"ok"}` |
| `GET_DEFAULT_PROCESS_NODE` | ✅ **新建流程的骨架来源** |
| `DESIGNER_SAVE` | ✅ 创建 / 编辑 / 暂存均成功 |
| `VERSION_MANAGER_DATA_JSON_PLUS` | ✅ 版本列表 |
| `VERSION_MANAGER_PUBLISH` | ✅ 发布成功 |
| `PROCESS_REMOVE` | ✅ 删除成功（参数 `groupId` 传 processDefId） |
| `DEF_CREATE_PAGE` | ⚠️ 返回 **HTML 页面**（8KB），不是 JSON |
| `DESIGNER_HOME` | ⚠️ 同上，返回 HTML |

**F2. 删除流程（✅ 已完整实测）**

删除流程有两条可用路径，语义不同：

| 手段 | 参数 | 行为 |
|---|---|---|
| `PROCESS_REMOVE` | `appId` + **`groupId`** | **按流程组删除**，组内所有流程一起没 |
| `VERSION_MANAGER_REMOVE` | `appId` + `processDefId` + `groupId` | 删单个版本；组内仅 1 版时返回「第一个版本不允许删除」 |

#### 判断删除是否真的成功：看 `msg`，不看 `result`

这是最容易误判的地方——**两种结果的 `result` 都是 `"ok"`**：

```jsonc
// ✅ 真的删了
{"msg":"删除成功","result":"ok"}

// ❌ 什么都没做
{"msg":"","result":"ok"}
```

> 🔴 **`result:"ok"` 不是成功信号**。必须检查 `msg` 是否等于「删除成功」，
> 并用「回读」二次确认（见下方判据表）。

#### 必须用**平台的** `groupId`，不能用手里的值

`groupId` 由平台在保存时**重新分配**——`define` 里写入的值不一定是最终值。

实测（2026-11-10）：

```text
创建流程时我写入的  processGroupId = obj_8bafc4537c2b4ce8aa4c...
平台保存后实际的    processGroupId = obj_bf79d5620730407b9503ba442810a745   ← 被改写

用「我写入的值」删除  → msg:""      目录仍在   ❌
用「平台的实际值」删除 → msg:"删除成功" 目录消失   ✅
```

**正确做法**：

```java
// 1. 保存后重新读 define，取平台实际分配的 groupId
define = DESIGNER_DEFINE_DATA_JSON(appId, processDefId)
gid = JSON.parse(define.processProperties).processGroupId

// 2. 用这个值删除
PROCESS_REMOVE(appId, gid)      // 检查返回的 msg == "删除成功"
```

> ⚠️ 这与 F1 里"写入时要自己生成独立 `groupId`"并不矛盾：
> **写入时**要保证不与别人的组冲突（用骨架的固定值会撞车），
> **删除时**必须用平台最终落库的那个值。两者都要以**回读到的值**为准。

#### 删除后的判据（四项，缺一不可）

| 检查 | 期望 |
|---|---|
| `PROCESS_REMOVE` 返回 | `msg == "删除成功"` |
| `DEFINE_DATA_JSON` | 报 `ERROR0020`（流程定义文件不存在） |
| `VERSION_MANAGER_DATA_JSON` | `totalRecords = 0` |
| `repository/process/<id>/` | 目录不存在 |
| `APP_MODEL_MANAGE_LIST` | 列表中无该项 |

> **不要用 `model.list` 判断**——它有 `ProcessDefCache` 缓存滞后（实测等 35 秒仍陈旧）。
> 用 `CONSOLE_M_COMPONENT_APP_MODEL_MANAGE_LIST` 或直接看磁盘。

#### F3. 接入 MCP 时实测到的四条补充约束（2026-11-11）

在 Java 侧实现 PROCESS 的 `discover/plan/apply` 时，又发现四条此前未记录的约束：

**① `define` 的顶层 `uuid` 每次读取都会变**

连续两次调用 `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON`，返回的 `uuid` 不同；
而 `elements` / `page` / `processProperties` 完全稳定。

```text
第 1 次: uuid = obj_26d1e27183e24a26bcfdbba615c9a580
第 2 次: uuid = obj_7eac39bb24a145679e5ed077a74bb482   ← 变了
其余键:  全部相同
```

**影响**：如果把完整 `define` 的哈希当基线 checksum，校验会**永远不一致**。
**对策**：计算摘要时剔除顶层 `uuid`。

> 注意这与「写入时必须让 `uuid == processDefId`」不冲突：
> 写入时那个 `uuid` 是本次提交的值，读取时平台会另行生成一个。

**② `GET_DEFAULT_PROCESS_NODE` 的 `sourceProcessDefId` 不能为空**

传空会抛 `NullPointerException: processDefId can not be Null`
（`BPMNFile.getInstance:88`）。必须指向**同应用内一个已存在的流程**作为模板来源。

**③ 流程显示名在 `processProperties.defaultInstanceTitle`**

只改 define 顶层的 `processName` **不生效**——平台读的是
`processProperties.defaultInstanceTitle`。两个都要改，否则列表与快照会不一致。

**④ 部分 cmd 返回裸值而非 JSON 信封**

`CONSOLE_M_PROCESS_DESIGNER_CHECKOUT_STATE_UPDATE` 返回 `1`（纯文本），
按 JSON 解析会报错。这类命令只需关心「有没抛错」，应走容错分支。

#### F4. 发布的参数陷阱（2026-11-11 实测）

`CONSOLE_M_PROCESS_VERSION_MANAGER_PUBLISH` 的参数是
`currentProcessDefId` + `isVue`（从 `ProcessDesignController` 的注解读出）。
但**只传 `currentProcessDefId` 会静默失败**：

```text
{currentProcessDefId, isVue}              → {"msg":"流程发布失败","result":"ok"}
{processDefId, currentProcessDefId, isVue} → {"msg":"流程发布成功","result":"ok"}
```

**必须同时传 `processDefId` 和 `currentProcessDefId`**。

两条判据陷阱：
1. **成败在 `msg`，不在 `result`**——成功与失败**都是** `result:"ok"`；
2. 发布后应独立回读 `VERSION_MANAGER_DATA_JSON` 的 `versionStatus` 确认
   （`0`=设计、`1`=运行），不要只信命令返回。

```text
回读确认: versionNo=1.0 versionStatus=1 releaseTime=2026-11-11 13:51:49
```

注意 `versionNo` 是 `1.0` 这种**小数形式**，与 `processProperties.versionNo` 的整数
`1` 不是同一字段。

#### F5. 流程版本模型：`versionId` 稳定、`processDefId` 每版都变 🔴

6.3GA 管理员可直接使用 MCP `process.version.list` 和 `process.version.create_draft`。复制时指定当前运行版，版本序号取同谱系最大值。新建后回读草稿 ID 与旧版本状态，详见[设计版插入审批实测](../05-实施交付/已运行流程的变更.md#从运行版复制草稿并插入审批)。

6.3GA 的保存命令、版本管理入口及 ID 组合参见[版本保存故障与修复](../05-实施交付/已运行流程的变更.md#版本保存故障与修复)。发布后按 `ID` 精确匹配目标行。原版停用时不能把列表第一行当成运行版。

这是流程建模**最容易踩错的一条语义**，直接关系到删除安全。

| 标识 | 稳定性 | 含义 |
|---|---|---|
| `processGroupId` | 一个流程（含全部版本）一个 | **删除的单位** |
| `versionId` | **跨版本不变** | 流程谱系的稳定标识 |
| `processDefId` | **每迭代一版就变** | 具体某一版的标识 |

**迭代一版新的**：`processDefId` 换成新值，`versionId` 保持不变。
所以 `versionId` 才是「这是哪个流程」，`processDefId` 只是「这是哪一版」。

磁盘上的体现（`repository/process/<versionId>/<versionId>.bpmn`）：

```text
目录名 = obj_63062d3c87424111909e6225ba9e34d   ← versionId，稳定
  ├─ obj_....bpmn        当前版  processDefId = obj_63062d...
  └─ obj_..._1.bpmn ...  历史快照（同一 processDefId 的历次保存）
```

**两条由此推出的硬规则**：

1. **写入时 `versionId` 必须继承，不能改写成 `processDefId`。**
   强设会让「给已有流程新建版本」变成「另起一个新流程」，版本历史断裂。
   只有全新流程（无谱系）才让 `versionId = processDefId`（首版两者相同）。

2. **`processGroupId` 决定删除范围，绝不可共享。**
   见 F6。

#### F6. 按分组删除会连带删除，必须做独占性校验 🔴

`CONSOLE_M_PROCESS_REMOVE` 的参数是 `groupId`，**删除的是整个分组**——
分组里只要还有别的流程，就会被一起删掉，且**无法恢复**（无回收站、无备份）。

**已发生的真实事故**（2026-11-11）：用 `GET_DEFAULT_PROCESS_NODE` 建新流程时，
骨架 define 取自应用内某个既有流程（`sourceProcessDefId` 指向它），
**骨架自带那个流程的 `processGroupId`**。新流程若沿用了它，两者就同组；
之后按 groupId 删除新建的测试流程，**把那个无关的既有流程一起删掉了**。

**防护措施**（已写入 `ModelApplyService`）：

```text
CREATE : 一律分配全新 processGroupId，绝不继承骨架
UPDATE : 沿用基线自己的 groupId（否则版本历史断裂）
DELETE : 删除前枚举该 groupId 下的全部成员，
         若除自己外还有其它流程 → 抛 GROUP_NOT_EXCLUSIVE 拒绝删除
```

删除判据仍是 `msg`（见 F2）；但**在到达命令之前，独占性校验就该拦住**。

#### F7. `define` 的三个致命读写成对陷阱 🔴

用 MCP 落地真实业务流程时，在 `define` 上连踩三个坑，每个都会导致**静默失败**。

**① `define.uuid` 每次读取都是新的随机值**

```text
第1次 discover: uuid = obj_2f3dd8a788ac4668a92ffac1fa34d43a
第2次 discover: uuid = obj_96bb9b27ddd249e4a36f095fcbe57366   ← 完全不同
```

它**与流程无关**，只是平台读取时随手生成的。

**后果**：把 discovered 的 define 原样回传保存，平台会把这个随机值当成新流程 id
→ 分组里多出一个 `versionNo` 相同、状态都是「运行」的**幽灵版本**：
出现在列表里、磁盘无目录、读取报错、命令也删不掉。

**对策**：**写入前无条件覆盖** `define.uuid = processDefId`，不要相信入参里的值。

**② 改节点名必须同时设 `title` 和 `text`**

元素上两个字段都存在，只改 `title` **会被平台完全忽略**（但 `SAVE` 仍返回成功）：

```text
只改 title          → SAVE ok, data.result=success, 回读 title 仍是旧值
title + text 都改   → 回读两个字段都变成新值 ✅
```

**对策**：改显示名必须成对写。

**③ `SAVE` 返回 success 不等于内容真的写进去了**

上面两坑的共同表现：`{"result":"ok","data":{"result":"success"}}`，
版本文件也真的生成了（`_N.bpmn` 落盘、`.draw` 写了备注），但**里面的属性是旧的**。

**对策**：每次保存后必须**回读比对具体字段**，不能只看 `SAVE` 的返回。
`ModelSnapshot` 的 checksum 只能证明「变了」，不能证明「改对了」。

#### F8. 骨架流程是空壳，业务属性全靠完整 define

`GET_DEFAULT_PROCESS_NODE` 生成的骨架，任务节点业务属性全是平台默认值：

| 属性 | 骨架默认值 | 业务上通常需要 |
|---|---|---|
| `routeClazzName` | `DynamicUsers`（任意指定） | 具体角色/部门/主管 |
| `humanPerformerName` | 「任意指定」 | 实际审批人 |
| `formSets` | **`[]`（未绑表单）** | 绑定申请单 |
| `commentModels` | 默认同意/不同意 | 业务需要的审批菜单 |
| `sequential` | `-1` | 会签/串签时需明确 |

**结论**：`model.apply` 的**最小入参只能建出空壳流程**，
要落地真实业务必须传**完整 `define`**（含 `elements`，其中每个 userTask 的
`dataAttributes[name=AWSProperties]` 是 URL 编码的业务属性 JSON）。

这条是 MCP 落地业务流程的**核心限制**，调用方必须知道。

#### F9. 构造 `define` 的四个必踩坑（2026-11-11 实测）🔴

用程序生成 `define` 时，平台校验器只回一句「文件校验失败，请查看右侧校验信息列表」，
**不指出哪里错**。实测踩了四个坑，全部表现为这一句：

**① `AWSProperties` 的 `value` 必须 URL 编码**

```text
骨架:  "value": "%7B%22incoming%22%3A%5B%5D..."     ← URL 编码
错误:  "value": "{\"incoming\":[]..."              ← 纯 JSON
```

传纯 JSON 时校验器报的是 **「JSON格式错误」**（`data.errorInfo` 里能看到，
`msg` 里看不到）。注意 `Name`/`documentation` 等普通字段**不编码**，只有
`AWSProperties` 编码。

**② 必需的键一个都不能少**

- `userTask.dataAttributes` 实测 **12 项**（`Name`/`documentation`/`AWSProperties`/
  `loopCharacteristics`/`isSequantial`/`isForCompensation`/`renderings`/
  `implementation`/`resources`/`ioSpecification`/`dataInputAssociations`/
  `dataOutputAssociations`）；
- `userTask.processProperties` 有 **115 个键**、流程级 `processProperties` 有 **71 个**。

**对策**：不要手写。先调 `GET_DEFAULT_PROCESS_NODE` 拿骨架，**以骨架为底**改，
只覆盖业务字段。

**③ 值的类型必须与骨架一致**

| 键 | 正确类型 | 易错写法 |
|---|---|---|
| `routeTxt` | **对象** | 传 JSON 字符串 |
| `routeJSONObject` | **对象** `{"$ref":...}` | 传字符串 |
| `operatingAuthorization` | **字符串** `"[]"` | 传数组 |

**④ `routeTxt.routeType` 必须是完整类名**

```text
错误: routeType = "any"                       → routeClazzName 被覆盖成 "any"，流程不可用
正确: routeType = "com.actionsoft...user.DynamicUsers"
```

平台用 `routeType` 反推 `routeClazzName`。传短名会把类名覆盖掉，
而且**保存与校验都通过**，只有运行时才发现审批人错了。

**⑤ 节点的 `incoming`/`outgoing` 要回填**

每个节点的 `AWSProperties.incoming/outgoing` 必须列出相邻连线的引用
（含连线 id 的摘要对象）。因此生成时要**两遍**：先造连线拿 id，再回填节点。

#### F10. `SAVE` 的成败要看 `data.result`，不是顶层 `result` 🔴

生成含分支的 `define` 时，平台返回：

```jsonc
{"result": "ok",                                    // ← 顶层是 ok
 "data": {"result": "failure",                      // ← 真正的判据
          "jsonList": [{"errorText": "排他网关节点必须有一条出线"}]}}
```

**顶层 `ok` 完全具有误导性**：内容一点没写进去，磁盘无目录，但按传统的
「看 `result`」判据会当成保存成功。

**正确判据**：`data.result == "success"`；失败时 `data.jsonList[0].errorText`
给出可直接定位的中文原因（比 `VALIDATE` 的「文件校验失败」有用得多）。

> 与 F4（发布）、F6（删除）同一类陷阱：**同一个平台，成败判据散落在
> 顶层 `result` / 顶层 `msg` / `data.result` 三个位置**，必须逐个命令确认。

#### F11. 网关分支的三条实测规则

**① 分支节点与网关必须形成完整拓扑**

平台的「排他网关节点必须有一条出线」不仅指出线数量，还检查拓扑合理性。
生成时要注意：

```text
正确：任务 → [分流] ─┬→ 路径A ─┐
                     └→ 路径B ─┴→ [汇聚] → 下一任务
错误：任务 → [分流] → 下一任务        ← 主线绕过了分支
      [分流] ─┬→ 路径A
              └→ 路径B
```

即：**分支段的出口是「汇聚网关」，主链必须连汇聚网关而非分流网关**。

**② 节点的 `incoming`/`outgoing` 必须回填**

每个节点的 `AWSProperties.incoming/outgoing` 要列出相邻连线引用（含**连线 id**）。
分流网关只有出边、没有入边，因此回填时要遍历「入边 ∪ 出边」的节点集合，
只按入边遍历会漏掉它。

**③ 生成时不要做二次 Unicode 反转义**

`AWSProperties` 的写入流程是：

```text
对象 → toJSONString() → 非 ASCII 转成 Unicode 转义 → URL 编码 → 存入 value
```

读取回填时**只需 URL 解码**。若再叠加一次 Unicode 反转义，会把字符串里
合法的转义序列改坏，产出非法 JSON，导致**整段回填被静默丢弃**
（表现为节点 in/out 全为 0，平台报「网关必须有一条出线」）。

#### F12. 会签 / 串签的字段取值

| 入参语义 | `sequential` | 说明 |
|---|---|---|
| 并签（会签） | `1` | 全部办完才推进 |
| 串签 | `0` | 逐个通知 |
| 不开启 | `-1` | 单人办理（骨架默认） |

配套：`loopCardinality`（int，人数上限）、`completionCondition`（double，
完成率 0–1，**仅并签有意义**）。三者都在任务的 `AWSProperties` 顶层。

#### F13. 子表自举与组件推断（2026-11-12 实测）

**① 读表单配置的参数是 `formDefId`，不是 `id`**

```text
CONSOLE_M_FORM_DESIGNER_PLUS_GETJSON
  id=70d524e3...        → formConfig 12 键，grids=0     ← 拿到的是设计器面板
  formDefId=70d524e3... → formConfig 35 键，grids=1     ← 真正的表单配置
```

排查子表时用错参数，会得出「这张表单没有子表」的错误结论。

**② 建子表必须有可克隆的 grid 结构 → 需要自举**

`grids[0]` 里 `gridSetting` 有 **32 个键**（工具栏/分页/列宽/树形等），
缺键会让平台抛 **NPE**（不是友好报错）。所以新建子表只能克隆既有结构。

若环境里还没有任何带子表的表单，就形成死循环：
「建子表要先有模板，模板本身也要有子表」。

**对策**：项目内置 `grid-template.json`（资源文件），只保留
**结构与系统列**，剥离原表单的 BO 引用。`templateFormId` 找不到时自动用它兜底。
实测自举出的 grid：`gridSetting` 32 键、8 系统列、业务列正确、`layout` 含 grid。

**③ 子表列组件要按 BO 字段类型推断**

子表字段若不显式给 `component`，早期实现整列沿用模板列
（模板业务列是 `AWSUI.Text`），导致数字/日期字段在子表里都变成单行文本。

修正后的优先级：

```text
显式 component > 子表 BO 字段类型推断 > 模板列
```

实测：`HOURS(number)` → `AWSUI.Number`、`START_DATE(date)` → `AWSUI.DateTime`。

**④ BO 字段改类型时组件要跟着换**

`expandBo` 的组件解析原来是「显式 > 基线 > 类型默认」。
UPDATE 把字段类型从 `TEXT` 改成 `NUMBER` 时，基线有旧组件，会一直沿用
旧组件 —— 表现为「字段类型是数字，控件还是单行文本」。

**修正**：类型变化时跳过基线组件，直接用新类型的默认组件。

#### F14. 画布三要素：`path` / `linkerType` / 折点 🔴

用程序生成 `define` 时，"数据齐全但画布空白"或"连线消失"的三个根因。
三者都**不报错**——`SAVE` 返回 success、API 回读正常、BPMN 文件照常落盘，
只有打开设计器才看得出来。

**① 元素的 `path` 不能为空**

`path` 是**绘制指令**（`move`/`line`/`quadraticCurve`/`close`），不是元数据。

```text
path=[]  → 画布上一片空白（元素存在但画不出来）
正确值  ：userTask 3 段、start/endEvent 1 段、泳道/泳池 2 段、网关 3~4 段
```

配套的 `attribute`（可编辑性）、`resizeDir`（可拖拽方向）、
`fillStyle`/`lineStyle` 也必须给，留空会让平台套默认样式
（实测网关变成**实心蓝菱形**，看着像另一个图标）。

**② `linkerType` 必须是 `"broken"`，不是 `"sequenceFlow"`**

```text
linkerType="sequenceFlow"  → 连线**完全不渲染**（节点正常、连线全丢，无 JS 报错）
linkerType="broken"        → 正常，配合 lineStyle 里的
                              beginArrowStyle/endArrowStyle 画出箭头
```

**③ 连线的 `dataAttributes` 只放 `AWSProperties`**

节点是 `Name`/`documentation`/`AWSProperties` 三项，
但**连线只有 `AWSProperties` 一项**。多塞 `Name` 等会干扰渲染。

#### F15. `from`/`to` 锚点与折点规则（实测确定）

**锚点在边框上，不在中心**：

```text
水平向右: from(右边缘)  to(左边缘)
垂直向下: from(下边缘)  to(上边缘)
```

**`angle` 是该边缘的朝向（指向节点内部）**：

| 边缘 | angle |
|---|---|
| 左 | `0` |
| 右 | `π`（3.14159） |
| 上 | `π/2`（1.5708） |
| 下 | `3π/2`（4.71239） |

> 注意**不是**"朝对方的方向"。右边缘的 `from` 是 `π`（朝左）。

**`points` 放直角拐点，用来消除斜线**：

```text
两端共轴（同 y 或同 x）  → points = [] 或两点重合，自然是直线
两端错轴                → points = [拐点]，路径变成「横→竖」或「竖→横」
                          横向出线先横后竖：拐点 = (目标x, 起点y)
                          纵向出线先竖后横：拐点 = (起点x, 目标y)
```

实测：分支场景用「先横后竖」的单个拐点，8 条连线**全部水平/垂直，斜线 0**。

> ⚠️ 早期把 `points` 写成完整折线（含首尾）会导致连线消失；
> 只放**中间拐点**，首尾由 `from`/`to` 提供。

#### F16. 排他网关的默认出线（`defaultLine`）

**平台记法**：默认出线是**网关元素**上的一个指针，不是连线自己的属性。

```text
网关元素.defaultLine = "<某条出线的 linkId>"
```

被指向的那条连线**照常携带条件与文字**，两者不冲突——
`defaultLine` 只回答「所有条件都不满足时走哪条」。

**设置规则**（按出线条数区分，勿混为一谈）：

| 出线条数 | 行为 | 原因 |
|---|---|---|
| **1 条** | **强制**设为默认 | 单条出线若带条件且未命中，流程会**永久停在网关**。这是平台约束，属兜底修复，无需调用方声明 |
| **多条** | 只看 `paths[].default`，不指定就不设 | 走哪条由**业务规则**决定，生成器不该猜也不该自动挑 |

> 反面教材：早期实现给"全部带条件"的分支自动把末条降级为默认并清掉其条件。
> 两个错：① 多条出线本不该由工具决定；② 清条件破坏了业务语义。

**写入顺序**：先建各路径的出线（写入条件），再把选中那条的 `linkId` 写回网关的 `defaultLine`。

**实测量**：

```text
单条出线（带条件）→ defaultLine 指向它，条件保留，warning 提示已强制兜底
多条出线 + default:true → defaultLine 指向指定线，条件与 label 保留
多条出线 + 未指定       → defaultLine 为空，无 warning
```

#### F17. 竖向布局（`layout: "vertical"`）

同一个 `tasks[]` 可产出两种走向，靠 `desiredContent.layout` 切换。

| 值 | 阶段排列 | 主轴 | 泳池泳道 |
|---|---|---|---|
| `horizontal`（默认） | 沿 x | y 固定 | 生成 |
| `vertical` | 沿 y | x 固定 | **不生成** |

**不是简单交换 x/y**，有三处要单独处理：

1. **阶段厚度**用 `NODE_H + 间距`，不能沿用横向的 `TASK_W + LANE_PAD`
   （后者会在节点间拉出 300+ 的空当）。
2. **分支**：网关上下分列（分流在上、汇聚在下），各路径**左右**展开，
   每条路径自身仍自上而下串接。
3. **开始/结束事件**按**实际节点位置**反推，不能用阶段起点。
   阶段有厚度、节点在阶段内居中，直接用 `stageTop + 留白` 会与节点重叠
   （实测重叠 10px）。

**通用的是** `borderPoint`：它按节点相对位置选边框点，
主轴方向变了会自然选中上下边缘而非左右边缘，无需分叉。

**实测**：竖向 5 节点 + 2 路分支，连线 0 斜线。

#### F18. 流程启动权限（`platform.processStart`）🔴

**发布成功 ≠ 能启动。** 流程 `versionStatus=1` 后，除 admin 外仍需显式授权。

**查询权限组是两级**（平台里「安全组」即「权限组」）：

```text
① CONSOLE_N_SEC_GROUP_JSON_DATA_TREE
   → data.categoryNames[].categoryName     实测: 系统 / 用户

② CONSOLE_N_SEC_GROUP_JSON_DATA
   categoryName=系统  start=1  limit=10
   → data[]（**直接是数组**，不是 {list:[]}）
```

实测组的 id（**因环境而异，必须现查，不可硬编码**）：

| 分类 | 权限组 | id |
|---|---|---|
| 系统 | 管理员组 | `ff6a0ce9-1a01-4091-b8c2-7eb3547b0c31` |
| 用户 | PAL专业用户 | `5cd55d85-fe90-4c35-9fbd-84de5b43281c` |
| 用户 | 普通用户 | `81bac52c-170a-46d0-9aff-8aa8a25b26c4` |

**授权**：

```text
CLIENT_M_COMMON_SECURITYGROUP_SAVE
  msaSvcId=base-service  appId=<appId>  id=<processDefId>  pid={}
  securityList=<6.3GA 新增组 ID，多项空格分隔>  permissionType=process
  params={"resourceId":"<processDefId>","resourceType":"platform.processStart"}
```

6.3GA 使用 `CLIENT_M_COMMON_SECURITYGROUP_JSON_DATA` 查询已有授权，只追加缺少的组，保存后再次回读。MCP 的 `securityGroupIds` 仍传数组。见[启动授权](../02-流程引擎/实例生命周期.md#34-授权)。

**🔴 排查陷阱**：

- `PermAPI.havingStartProcessPermission(uid, defId)` 单独调**可能返回 true**，
  而 `createProcessInstance` 仍报「没有启动权限」。两者不是同一判定链路
  （前者只看用户维度，后者叠加 AC 授权）。
- **admin 对所有流程免授权**。用 admin 测通不代表业务用户能用，
  验证权限必须换普通用户。
- 新建流程默认带 **1 个**启动权限成员（创建者），所以创建者自己能启动。

#### F19. `createProcessInstance` 与 `start` 是两步，且参数位易错 🔴

```java
// 第 0 步：预热定义缓存（漏掉会让 start 稳定失败，见下）
SDK.getRepositoryAPI().getProcessDefinition(processDefId);

// 参数顺序是 (processDefId, uid, title)
ProcessInstance inst = api.createProcessInstance(processDefId, uid, title);
api.start(inst);   // 单参数；不 start 则实例停在开始事件，不产生任务
```

**步骤语义**：`create` 只建实例（此时无任务），`start` 才执行开始事件、
走到第一个用户任务。实测 `create` 成功后 `start` 仍可能失败，
此时实例已入库但 `state` 不是 `active`，**半成品实例会留在库里**。

**🔴 预热定义缓存**：新建流程后直接 `start` 会报
「参数[NoneStartEvent事件定义]是必须的」，因为
`ProcessDefCache.getModel()` 返回的对象里 `getNoneStartEvents()` 为空。
先读一次定义即 100% 成功。平台上手工发起正常，是因为打开设计器时缓存已被填充。
详见 [02-流程引擎/实例生命周期.md](../02-流程引擎/实例生命周期.md) §4.1。

**🔴 `start` 用单参数版本**。两参数版 `start(inst, xxx)` 的第 2 个参数是
**`startEventId`** 而不是 `businessKey`；传 businessKey 会让引擎去
`getStartEvent(businessKey)` 找同名开始事件，必然找不到，报同一句
「NoneStartEvent」错——与被传入的业务字段毫无字面关联。

**🔴 `engineType` 影响 create 行为**：

| `engineType` | create 行为 |
|---|---|
| `0` 常规流程 | 只建实例，必须显式 start |
| `1` BO 驱动流程 | **create 即自动启动**，再调 start 报「不允许重复启动流程实例」 |

所以运行态封装要按 `engineType` 分支。

**办理任务的签名**：`completeTask(taskInstId, vars, uid)` —— 第 2 个是
**变量 Map**，第 3 个才是 uid。把按钮名传到 uid 位会报
「账户不存在。uid:同意」，像账号问题，实为参数错位。
最稳的写法是用对象重载 `completeTask(TaskInstance, UserContext)`。

#### F19b. 「NoneStartEvent 事件定义是必须的」的两种成因

同一句话有两个完全不同的原因，**都与开始事件定义无字面关系**。
区分方法是看平台日志堆栈的**最顶层 AT 行**：

| 堆栈顶层停在 | 成因 | 处理 |
|---|---|---|
| `ProcessBehavior.startProcessInst:246` | 定义缓存未预热 | 先 `getProcessDefinition()` 再 start |
| `ProcessCreater.getHumanPerformer:54` | 首节点 `routeTxt` 缺键 | 补全 15 键结构（见 F7/F9） |

引擎判定逻辑（反编译 `ProcessBehavior.startProcessInst`）：

```java
if (UtilString.isEmpty(startEventId)) {
    List<StartEventModel> events = def.getNoneStartEvents();
    if (events == null || events.size() == 0) throw ...;   // ← 成因一
    startEvent = events.get(0);
} else {
    startEvent = def.getStartEvent(startEventId);
    if (startEvent == null) throw ...;                     // ← 参数传错也走这里
}
```

**成因一难查的原因**：这个原因下模型文件、`routeTxt`、`processProperties`
全部正常。把两个流程的定义逐字段比对会得到「完全一致」的结论——
差异确实不在定义内容里，而在运行时缓存状态。

#### F20. 运行态状态字段速查

| 位置 | 字段/方法 | 取值 |
|---|---|---|
| `processProperties` | `versionStatus` | `0`=设计 / `1`=运行 / `-1`=停用（6.3.GA.0808 版本管理实测） |
| `ProcessInstance` | `getControlState()` | `active` 等（**不是 `getState()`**） |
| `TaskInstance` | `getState()` | `1`=未办结（实测） |

> 6.3.GA.0808 版本管理在切版后将原运行版标为 `-1`。该版的在途任务仍可办理，重新发布该版本后可回到运行状态。早期修改 `engineType` 后无法启动的个案不能作为 `-1` 必须重建的依据。先核对同谱系的版本列表、目标定义和发起入口。见[切版和权限实测](../05-实施交付/已运行流程的变更.md)。

完整的启动链路与两类误导性报错见
[02-流程引擎/实例生命周期.md](../02-流程引擎/实例生命周期.md)。

#### F21. 按钮文案编码：`%uXXXX` 是读取期归一化，不是写入格式 🔴

**这个坑让我修了三次才定位，值得单独记。**

读任何平台自有流程的 `AWSProperties`，里面的中文按钮文案都是这个形态：

```text
"actionName":"%u63D0%u4EA4"
"completeButtonLabel":"%u529E%u7406"
```

**极容易误判**为「写入时也该用 `%uXXXX`」。**实际相反**。
去读磁盘 BPMN，平台存的是**真中文**：

```xml
actionName="提交"
completeButtonLabel="办理"
```

**即**：`%uXXXX` 只是 API 读回时的展示形式，平台内部数据是真中文。

| 写入形态 | 磁盘 BPMN 实际存 | 设计器 UI 显示 |
|---|---|---|
| `%u63D0%u4EA4` | `actionName="%u63D0%u4EA4"` | **`%u63D0%u4EA4` 字面量** ❌ |
| 裸中文 + `ensure_ascii=True` | `actionName="提交"` | **提交** ✅ |

**验证方法（不二法门）**：不要只看 `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON`
的返回值，一定要读磁盘文件：

```text
apps/install/{appId}/repository/process/{processDefId}/{processDefId}.bpmn
```

看 `actionName="..."` 的真实内容。API 返回值会骗人，磁盘不会。

**连带症状**：审核菜单只写 `name`/`label` 而不写 `actionName` 时，
设计器显示成「校验表单,」—— 平台把校验提示拼上来当文案了。

详见 [流程/审核菜单.md](./流程/审核菜单.md)。

#### 已知无法删除的情况：共享 `groupId` 的幽灵记录

若某流程与另一流程**共用 `groupId`**，则：

- 用 `groupId` 删 → **会把同组的正常流程一起删掉**
- 用 `processDefId` 当 `groupId` 传 → 静默无效（`msg` 为空）
- `VERSION_MANAGER_REMOVE` → `java.lang.NullPointerException`（`ProcessDefCache.getModel()` 取不到）

这类记录的成因是 **保存时 `uuid` 与 `processDefId` 不一致**（详见 §4.5 与审核菜单.md §8.1）：
平台把新 id 写进 BPMN 的 `<process id>`，文件仍按原目录名覆盖，于是列表索引里多出一条
**无文件、无目录、只在缓存里**的条目。

**排查**：该 id 在整个应用目录下 `grep` 不到，且无对应目录。

**清理**：删掉含该幽灵 id 的历史版本文件（`_N.bpmn` 等），或**重启平台**清缓存。
详见 [流程布局规范.md](./流程/流程布局规范.md) §4.5。

### 7.9.1 事故复盘：`groupId` 复用导致维护流程受损

**这是本次实测中最严重的一次误操作，且它有一个反直觉的根因，值得完整记录。**

#### 直接经过

1. 用 `GET_DEFAULT_PROCESS_NODE` 生成探针流程骨架并保存。
2. 用该流程的 `groupId` 调 `PROCESS_REMOVE` 清理探针。
3. 该 `groupId` **同时属于真实维护流程「MCP工具集发布」**，平台按组删除，**波及了它**。

#### 反直觉的根因（后续才查清）

我最初以为是"自己手工改错了 ID"。**但实测发现平台本身就埋着这个坑**：

> ⚠️ **`GET_DEFAULT_PROCESS_NODE` 对同一应用返回固定的 `processGroupId`**，
> 不管传入的 `processName` 是什么。

实测证据——同一应用、两个不同流程名，骨架返回**完全相同**的 `groupId`：

```text
processName=测试甲  → processGroupId=obj_10e52be3346c403db36ffc57a099a0d7
processName=测试乙  → processGroupId=obj_10e52be3346c403db36ffc57a099a0d7   ← 同一个
```

**所以只要照搬骨架的 `groupId`，用同一骨架创建的所有流程都会挤进同一个分组。**
我连续创建的两个探针就因此共用了一个分组——这正是事故的温床。

对照真实流程（各自独立）：

| 流程 | 分类 | groupId |
|---|---|---|
| `MCP工具集发布` | MCP服务配置 | `obj_f14a5f13...` |
| `建模计划` | MCP服务配置 | `obj_d20bab52...` |

**同在 `MCP服务配置` 分类，但 `groupId` 各不相同。** 说明分组既不是按应用、
也不是按分类复用，而是**每个流程独立一个**。

#### 正确做法

保存流程前，**为 `processGroupId` 生成一个独立的新值**（`obj_` + 31 位 hex），
不要照搬骨架返回的：

```java
// ❌ 错误：照搬骨架，会与同骨架创建的其他流程同组
pp.put("processGroupId", skeletonGroupId);

// ✅ 正确：每个流程独立生成
pp.put("processGroupId", "obj_" + randomHex31());
pp.put("processGroupName", processName);
```

保存后**必须回读验证分组独立性**：遍历该应用所有流程，确认没有两个流程共用 `groupId`。

#### 后果与恢复

维护流程 `MCP工具集发布` 是 `BO_EU_MCP_TOOL_DEFINITION.INPUT_SCHEMA` 等
**大文本字段的 `BINDID` 归属**（`WorkFlowBigText` 存储依赖流程实例）。
流程实例受影响后大文本读空，`capabilities` 报 `INPUT_SCHEMA 不能为空`，
7 个 MCP 工具全部不可用。

**恢复**：应用重载重新加载模型缓存后恢复正常。数据本身未丢失
（发布记录、7 个工具行、`formSets` + 25 个字段均在），受损的是大文本读取路径。

#### 教训

| 教训 | 说明 |
|---|---|
| **不能照搬骨架的 `groupId`** | `GET_DEFAULT_PROCESS_NODE` 对同一应用返回**固定值**，照搬会让所有流程挤进同一分组。**必须为每个流程独立生成** |
| `PROCESS_REMOVE` 的参数语义要看清 | 参数名是 `groupId`，删的是**组**，不是单个流程 |
| 删除前先验证归属 | 遍历应用内所有流程，确认该 `groupId` 只属于目标流程 |
| `result:"ok"` 不是安全信号 | 这个命令对牵连操作也返回 ok |

**维护视图流程的特殊性**：像 `MCP工具集发布` 这种维护视图流程，版本状态**默认就是「设计」**
（不是「运行」），这是正常状态，不需要处理。不要试图把它发布成运行版。

**H. 仍然待确认**

- [ ] `routeTxt` 的完整结构与参与者路由的写入方式（`potentialOwnerModel` 未细测）
- [x] ~~排他网关条件的 `extJson` 结构~~ → **已确认：条件不在 `extJson`，而在出边的 `AWSProperties.conditionItem`**，见 §7.9.2
- [x] ~~`AUTO_GRAPHIC_LAYOUT` 的 `direction` 取值集合~~ → 已确认：`vertical` / `horizontal`
- [ ] 除 `humanPerformerName/Id` 外还有哪些属性会被平台重新推导
- [ ] 并发保存同一 `processDefId` 的冲突行为
- [ ] `saas`/多应用下 `GET_DEFAULT_PROCESS_NODE` 的模板差异
- [ ] 带泳道时 `AUTO_GRAPHIC_LAYOUT` 的锚点是否真会错位（现有证据不纯，需对照实验）
- [ ] `GET_DEFAULT_PROCESS_NODE` 返回的固定 `groupId` 是设计如此还是缺陷



### 7.9.2 排他网关的分支条件（✅ 已实测跑通）

**条件不在网关节点上，也不在 `extJson` 参数里，而是在网关出边的 `AWSProperties.conditionItem`。**

这是实测确认的结论。之前以为条件由 `CONSOLE_M_PROCESS_EXCLUSIVEGATEWAY_DATA_JSON`
的 `extJson` 传入，实际该命令用于读取属性页数据，**不是写条件的通道**。

#### 存储位置

每条**出边**（`Linker`）的 `AWSProperties` 里：

```jsonc
"conditionItem": [
  {
    "itemName": "AMOUNT",        // 变量/字段名
    "itemTitle": "金额",          // 显示名（中文按 %uXXXX 转义存储）
    "compareType": "2",          // 比较方式，见下表
    "compareValue": "1000",      // 比较值
    "group": "1",                // 条件分组
    "groupOrderIndex": 0,        // 组内序号
    "contextScope": "",          // 上下文作用域
    "resourceSet": ""            // 资源集
  }
]
```

#### `ConditionItem` 字段（来自 `com.actionsoft.bpms.bpmn.engine.model.def.ConditionItem`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `itemName` | String | 参与比较的变量名 |
| `itemTitle` | String | 显示标题 |
| `compareType` | String | 比较方式（实测 `"2"` 可用，完整取值待补） |
| `compareValue` | String | 比较值 |
| `group` | String | 条件分组号（多条件用 `and`/`or` 组合时区分组） |
| `groupOrderIndex` | int | 组内顺序 |
| `contextScope` | String | 上下文作用域 |
| `resourceSet` | String | 资源集 |

#### 写入方式（已验证）

```java
// 1. 找到网关的某条出边（Linker）
// 2. 在其 AWSProperties 里放 conditionItem 数组
JSONObject props = JSON.parseObject(URLDecoder.decode(awsPropertiesValue, "UTF-8"));
props.put("conditionItem", List.of(conditionItem));
// 3. 重新 URL 编码写回（紧凑 JSON，中文按 %uXXXX）
```

实测：写入 `conditionItem` → `VALIDATE` 通过 → `SAVE` 成功 → **回读确认条件完整保留**。

#### 连带要求：默认连线

**网关必须有默认连线**，否则 `SAVE` 报 `ERROR0580`。做法是让某条出边充当默认分支：

| 位置 | 值 |
|---|---|
| 网关节点 `defaultLine` | 该出边的 id |
| 网关 `AWSProperties.defaultSequenceFlow` | **同一个**出边 id |

这条出边通常**不设 `conditionItem`**（作为兜底分支）。

#### 与连线文字的关系

出边的 `text` / `title` 是**画布上显示的文字**（如 `A公司`、`B公司`），
与 `conditionItem` 是两回事：前者只影响观感，后者驱动实际流转。两者可独立设置。

**依据**：`SequenceFlowModel` 上有 `conditionItem`（`List<ConditionItem>`）与
`orderIndex`、`compensateSQL` 字段，说明条件确实是连线级属性。

**I. 测试残留与恢复确认**

实测创建的探针流程（`MCP流程探针A/B/C`）**已全部删除**：底层文件不存在
（`DEFINE_DATA_JSON` 报 `ERROR0020`）、版本记录为 0。分组也已清理干净。

两次真实流程经确认**完好**：

| 流程 | 状态 |
|---|---|
| `MCP工具集发布`（维护视图） | ✅ `define` 可读，`formSets` + 25 个业务字段完整；版本状态「设计」属正常 |
| `建模计划` | ✅ 正常 |

MCP 侧端到端复核：`capabilities` 返回 7 个工具且 `inputSchema` 全部非空，
`model.list` 正常返回。事故影响已完全消除。

### 7.10 附录：流程命令全量索引（114 条）

7.1 GA 三个流程 Controller 的 `@Mapping` 全量清单，按用途分组。
标注「已述」的在正文有参数说明；其余是页面渲染、下拉数据、预览类命令，
建模自动化通常用不到，需要时再单独反编译取值。

**设计器（`ProcessBPMNDesignerController`）**

| cmd | 用途 |
|---|---|
| `CONSOLE_M_PROCESS_DESIGNER_PORTAL` | 设计器主页面 |
| `CONSOLE_M_PROCESS_DESIGNER_DEFINE_DATA_JSON` | 读 `define`（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_VALIDATE` | 整图校验（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_SAVE` | 保存（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_VIEW_BPMN_DATA_XML` | 导出 BPMN XML（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_PAGE` | 属性面板页面 |
| `CONSOLE_M_PROCESS_DESIGNER_SECURITY_AJAX` | 安全层数据 |
| `CONSOLE_M_PROCESS_DESIGNER_PARENTUSERTASK_DATA_JSON` | 用户任务清单（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_VERSIONS_DATA_JSON` | 历史版本（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_DEFINE_DATA_JSON` | 历史版本 `define`（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_HISTORY_RESTORE_VERSION` | 回滚版本（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_REMARK_UPDATE` | 版本备注（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_CHECKUSER` | 检校用户 |
| `CONSOLE_M_PROCESS_DESIGNER_GET_CHECKOUT_INFO` | 检出信息 |
| `CONSOLE_M_PROCESS_DESIGNER_GET_CHECKOUT_RIGHT` | 检出权限 |
| `CONSOLE_M_PROCESS_DESIGNER_CHECKOUT_STATE_UPDATE` | 检出状态（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_REMOVE_NODE_CHECK` | 删节点检查（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_COPY_PROCESSDEF` | 复制流程（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_DESIGN_SUBPROCESS` | 设计子流程 |
| `CONSOLE_M_PROCESS_DESIGNER_BPMN_IMPORT_APP_LIST` | 导入应用列表 |
| `CONSOLE_M_PROCESS_DESIGNER_PNG_URL_QUERY` | 流程图图片（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_PREVIEW_PAGE` | 预览页 |
| `CONSOLE_M_PROCESS_DESIGNER_TABLE_MODE_DATA` | 表格模式数据（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_TABLE_MODE_GET_NODE_DATA` | 表格模式单节点 |
| `CONSOLE_M_PROCESS_DESIGNER_TABLE_MODE_GET_SCREEN_CONTENT` | 表格模式屏幕内容 |
| `CONSOLE_M_PROCESS_DESIGNER_SEARCH_COMPANY_LIST` | 选人：公司 |
| `CONSOLE_M_PROCESS_DESIGNER_SEARCH_DEPARTMENT_LIST` | 选人：部门 |
| `CONSOLE_M_PROCESS_DESIGNER_COMMENTS_SETTING_COPY_TO_OTHER` | 意见设置复制 |
| `CONSOLE_M_PROCESS_USERTASK_BUTTONS_DEFAULT_ORDER` | 按钮默认顺序（已述） |

**属性页与数据触发器（`ProcessDesignerController`）**

| cmd | 用途 |
|---|---|
| `CONSOLE_M_PROCESS_DESIGNER_HOME` | 流程首页（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_PAGE_JSON` | 属性页读取（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_PROPERTIES_SAVE_JSON` | 属性页保存（已述） |
| `CONSOLE_M_PROCESS_AUTO_GRAPHIC_LAYOUT` | 自动布局（已述） |
| `CONSOLE_M_PROCESS_DATATRIGGER` | 数据触发器页 |
| `CONSOLE_M_PROCESS_DATATRIGGER_SAVE` | 保存触发器（已述） |
| `CONSOLE_M_PROCESS_DATATRIGGER_GETJSON` | 读触发器（已述） |
| `CONSOLE_M_PROCESS_DESIGNER_DATATRIGGER_ACTIONSETTING` | 触发器动作 |
| `CONSOLE_M_PROCESS_DESIGNER_DATATRIGGER_AUTO_MAPPING` | 自动映射 |
| `CONSOLE_M_PROCESS_DESIGNER_DATATRIGGER_GETBO_BY_FORMID` | 按表单取 BO |
| `CONSOLE_M_PROCESS_ATTRIBUTE_FILTER_DATA_SAVE` | 属性过滤保存 |
| `CONSOLE_M_PROCESS_FORM_MODEL_VERSION` | 表单模型版本 |
| `CONSOLE_M_PROCESS_USERTASK_FORM_ITEM_JSON` | 表单项 |
| `CONSOLE_M_PROCESS_USERTASK_FORM_TEMPLATE_JSON` | 表单模板 |
| `CONSOLE_M_PROCESS_AI_COPILOT_CONFIG_JSON` | AI 副驾配置 |
| `CONSOLE_M_PROCESS_AI_AOTUMATION_LIST_BY_FORMDEFID` | 按表单列自动化（原文拼写 `AOTUMATION`） |
| `CONSOLE_M_PROCESS_CC_DATA_SERVICE_JSON` | CC 数据服务 |
| `CONSOLE_M_PROCESS_DEVELOPMENT_DESIGNER_HOME_JSON` | 开发设计器首页 |
| `CONSOLE_M_PROCESS_DEVELOPMENT_DESIGNER_PATUSABLE_URL` | 开发设计器 URL |
| `CONSOLE_M_PROCESS_PROCESS_GROUP_LIST_JSON` | 流程分组列表 |
| `CONSOLE_M_PROCESS_RUNTIMECLASS_GETCLASSBYEVENT_JSON` | 按事件取类（Vue） |
| `CONSOLE_M_PROCESS_RUNTIMECLASS_VALIDATE_JSON` | 类校验（Vue） |
| `CONSOLE_M_PROCESS_GET_DEFAULT_PROCESS_NODE` | **生成新流程骨架**（已述，实测） |

**列表、生命周期与版本（`ProcessDesignController`）**

| cmd | 用途 |
|---|---|
| `CONSOLE_M_PROCESS_DEF_GET_PROCESS_GROUP_LIST` | 分组列表（已述） |
| `CONSOLE_M_PROCESS_DEF_CATEGORY_JSON` | 分类（已述） |
| `CONSOLE_M_PROCESS_DEF_CREATE_PAGE` | 新建页（已述） |
| `CONSOLE_M_PROCESS_DEF_MOVE_SAVE` | 移动（已述） |
| `CONSOLE_M_PROCESS_GROUPNAME_SAVE` | 分组改名（已述） |
| `CONSOLE_M_PROCESS_REMOVE` | 删除流程（已述） |
| `CONSOLE_M_PROCESS_GET_PROCESS_MODEL_BY_MODELID` | 模型摘要（已述） |
| `CONSOLE_M_PROCESS_CHECK_ELEMENT_INSTANCE` | 元素实例检查（已述） |
| `CONSOLE_M_PROCESS_DOWNLOADXML_DATA_JSON` | 下载 XML（已述） |
| `CONSOLE_M_PROCESS_UPLOADXML_SAVE` | 导入 XML（已述） |
| `CONSOLE_M_PROCESS_DOC_TAB_OPEN` | 流程文档页 |
| `CONSOLE_M_PROCESS_DOCUMENT_GETDOC` | 读文档 |
| `CONSOLE_M_PROCESS_DOCUMENT_MAIN_READ` | 文档正文 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_PAGE` | 版本管理页 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_DATA_JSON` | 版本列表 |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_DATA_JSON_PLUS` | 版本列表 Vue（已述） |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_PUBLISH` | 发布（已述） |
| `CONSOLE_M_PROCESS_VERSION_MANAGER_REMOVE` | 删版本（已述） |
| `CONSOLE_M_PROCESS_RUNTIMECLASS_GETCLASSBYEVENT` | 按事件取类（已述） |
| `CONSOLE_M_PROCESS_RUNTIMECLASS_VALIDATE` | 类校验（已述） |
| `CONSOLE_M_PROCESS_SERVICETASK_RUNTIMECLASS_VALIDATE` | ServiceTask 类校验（已述） |
| `CONSOLE_M_PROCESS_USERTASK_RUNTIMECLASS_VALIDATE` | 用户任务类校验（已述） |

**用户任务专题（`ProcessDesignController`）**

| cmd | 用途 |
|---|---|
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_SELECTFORM_OPEN` | 选表单页面 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_SELECTFORM_DATA_JSON` | 选表单数据 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_BINDFORM_SAVE` | 绑定表单（已述） |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_BINDFIELD_SAVE` | 绑定字段（已述） |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_ACCESSLIST_PAGE` | 访问授权页 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FORM_ARRORUP_SAVE` | 表单上移 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FORM_ARRORDOWN_SAVE` | 表单下移 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FORM_SUB_REMOVE` | 移除子表单 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FORM_SHARELINK` | 共享链接 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FORM_SHARELINK_SECURITY_AJAX` | 共享链接安全 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_COPYTOALL_SAVE` | 复制到其它节点（已述） |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_COPYTOALL_SAVE_MULITY` | 批量复制 |
| `CONSOLE_M_PROCESS_USERTASK_ACTIVEAPP_FIRSTNODE_INITDEFAULTPROPERTY` | 首节点默认值（已述） |
| `CONSOLE_M_PROCESS_USERTASK_DEFAULT_PROPERTIES_JSON` | 默认属性（已述） |
| `CONSOLE_M_PROCESS_USERTASK_FORM_DISPLAY_PREVIEW_PAGE` | 表单显示预览 |
| `CONSOLE_M_PROCESS_USERTASK_GETFORMCOLUMNINFO` | 表单列信息 |
| `CONSOLE_M_PROCESS_USERTASK_SETTINGROUTEREF_PAGE` | 路由页 |
| `CONSOLE_M_PROCESS_USERTASK_SETTINGROUTEREF_SAVE` | 路由保存（已述） |
| `CONSOLE_M_PROCESS_USERTASK_SETTINGROUTEREF_ROLEGROUP_DATA_JSON` | 组织路由候选（已述） |
| `CONSOLE_M_PROCESS_USERTASK_BUTTON_SAVE` | 按钮保存（已述） |
| `CONSOLE_M_PROCESS_USERTASK_BUTTON_EXEC_CHECK` | 按钮执行检查 |
| `CONSOLE_M_PROCESS_USERTASK_AUDITMENUS_PAGE` | 审核菜单页（已述） |
| `CONSOLE_M_PROCESS_USERTASK_AUDITMENUS_ARRORUP` | 审核菜单上移（已述） |
| `CONSOLE_M_PROCESS_USERTASK_AUDITMENUS_ARRORDOWN` | 审核菜单下移（已述） |
| `CONSOLE_M_PROCESS_USERTASK_AUDITMENUSLIST_REMOVE` | 审核菜单删除（已述） |
| `CONSOLE_M_PROCESS_USERTASK_MESSAGE_CREATE` | 通知创建 |
| `CONSOLE_M_PROCESS_USERTASK_MESSAGE_CREATE_JSON` | 通知创建 Vue（已述） |
| `CONSOLE_M_PROCESS_USERTASK_CONST_CREATE_DATA_JSON` | 常量创建（已述） |
| `CONSOLE_M_PROCESS_USERTASK_CONST_REMOVE` | 常量删除 |

**网关、服务任务与调用活动（`ProcessDesignController`）**

| cmd | 用途 |
|---|---|
| `CONSOLE_M_PROCESS_EXCLUSIVEGATEWAY_DATA_JSON` | 排他网关条件（已述） |
| `CONSOLE_M_PROCESS_SERVICE_MAPPING` | 服务映射（已述） |
| `CONSOLE_M_PROCESS_SERVICE_TYPE_INFO` | 服务类型信息 |
| `CONSOLE_M_PROCESS_SERVICETASK_MAPPING_PAGE` | 服务任务映射页 |
| `CONSOLE_M_PROCESS_SERVICETASK_SERVICELIST_DATA_JSON` | 服务列表 |
| `CONSOLE_M_PROCESS_CALLACTIVITY_MAPPING_JSON` | 调用活动映射（已述） |
| `CONSOLE_M_PROCESS_CALLACTIVITY_CREATOR_PAGE` | 调用活动创建页 |
| `CONSOLE_M_PROCESS_CALLACTIVITY_CREATOR_PAGE_JSON` | 调用活动创建页 Vue |
| `CONSOLE_M_PROCESS_CALLACTIVITY_SUBPROCESS_DATA` | 子流程候选（已述） |
| `CONSOLE_M_PROCESS_EVENT_SIGNAL_MAPPING` | 信号事件映射 |
| `CONSOLE_M_PROCESS_EVENT_MESSAGE_MAPPING` | 消息事件映射 |

> 全量命令以 `aws-bpmn-modeler-7.1.GA.jar` 反编译为准。换版本后必须重新导出比对，
> 命令增删是 `CONSOLE_M_*` 类接口最常见的破坏性变化。
