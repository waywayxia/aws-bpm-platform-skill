# 表单组件配置 JSON 示例

6.3GA PC 已有表单可用 [form.describe](../../../63ga/mcp/6.3GA表单事件与权限建模.md#只读理解已有表单) 核对主子表组件、静态选项、基础字典和地址簿字段映射。

> 6.3GA 的附件见[主子表附件配置和实测](../../../63ga/mcp/6.3GA主子表附件建模与核验.md)。PC 普通附件使用 `anyFile` 与 `uiSetting.anyFileExtList`，与下面的 7.1 配置模板有差异。

> 6.3GA PC 的人员和部门选择请先看[统一地址簿与字段映射](../../../63ga/mcp/6.3GA人员部门选择与表单路由.md)。本机使用 `AWSUI.Address` 与内嵌 `addressSetting`，下文的 7.1 组件默认值不直接用于此场景。

> **来源**：7.1 GA 本地安装的组件默认配置模板
> `_platform.infra/template/page/console.m.form.plus.tpl.ui.default.config.htm`。
> 平台由 `BOService.initComponentSetting()` 读取该文件，作为设计器新建组件时
> `componentSetting` 的默认值。
>
> **适用范围**：7.1 GA 的表单+设计器（Vue）。6.3GA–6.4.2 的经典设计器使用另一套扁平结构，
> 见第 5 节。平台升级后模板可能变化，使用前按同一路径重新导出并比对。
>
> **注意**：本文记录的是设计器默认值，不是某个业务字段的最终保存值。实际保存时，
> 设计器会替换 `dataSource`、写入用户选择的选项/字典/关联表单，并把 `label`、
> `defaultValue` 等字段值同步进 `componentSetting`。

## 1. componentSetting 在表单定义中的位置

表单保存命令 `CONSOLE_M_FORM_DESIGNER_SAVE` 的 `formConfig.fields[]` 中，每个字段形如：

```jsonc
{
  "fieldName": "STATUS",
  "componentId": "AWSUI.ComboBox",
  "label": "状态",
  "componentSetting": { /* 本文第 4 节的组件配置 */ },
  "isDisplay": true,
  "required": false,
  "readonly": false,
  "security": { "display": true, "required": false, "readonly": false },
  "showRule": "",
  "iconFont": { "code": "", "color": "" },
  "columnWidth": 150,
  "id": "<与 layout 子项 id 相同>",
  "fieldType": "TEXT",
  "fieldLength": "64",
  "boDefId": "<boDefId>",
  "boDefName": "BO_EU_EXAMPLE"
}
```

几个容易混的点：

- `componentId` 决定组件类型，`componentSetting` 必须与该组件匹配，不能把 A 组件的配置写给 B；
- `label`、`defaultValue` 在字段外层和 `componentSetting` 中各有一份，设计器保存时通常两处都写；
- `layout` / `layoutMobile` 的 `children[].id` 必须与 `fields[].id` 一致；
- BO 字段模型（`BOItemModel.setComponentSetting`）保存的是 JSON 字符串，表单定义里是 JSON 对象。

## 2. 通用键说明

不同组件只包含下表中的一部分键，逐组件示例为准。

| 键 | 含义 |
|---|---|
| `label` | 组件默认显示名，如“单行”“列表” |
| `defaultValue` | 默认值 |
| `placeholder` | 空值提示 |
| `width` | 宽度，默认 `100%` |
| `maxlength` | 最大长度，多数组件为 `null` |
| `clearable` | 是否可清空 |
| `readonly` / `disabled` | 是否只读 / 禁用 |
| `dataSource` | 数据源对象，见第 3 节 |
| `config` | 扩展配置，默认 `{}` |
| `isAdvance` | 是否启用高级模式（下拉/单选/复选等） |
| `separator` | 多选值分隔符，默认 `,` |
| `multiple` | 是否多选 |
| `resultsSearch` | 结果是否可搜索 |
| `exportDataValidity` | 导出时是否校验数据有效性 |
| `hrefSelect` / `hrefSelVal` / `sourceFieldVal` / `formModelId` / `relateFieldVal` / `stateVal` / `winPosition` / `barTitle` / `barWidth` / `urlVal` | 关联选择、链接选择相关的一组键 |
| `colorSwitchInfo` | 选项颜色标记配置 |

## 3. dataSource 常用结构

### 3.1 常量 `NORMAL`

`Text`、`ComboBox`、`RadioGroups`、`CheckboxGroups` 的模板默认值都是 `NORMAL`：

```json
{
  "cons": "1:启用|0:停用",
  "type": "NORMAL",
  "name": "常量",
  "list": [
    { "label": "启用", "value": "1" },
    { "label": "停用", "value": "0" }
  ],
  "isShowColorSwitch": false,
  "config": {}
}
```

- `cons` 是设计器维护的 `值:显示值|值:显示值` 串；
- `list` 是结构化选项数组，两者内容对应；
- 运行时的选项读取路径见 `03-扩展开发/前端/表单组件运行时属性.md` 的 5.5–5.7 节。

### 3.2 基础字典 `KEYDICT`

```json
{
  "dictAppId": "com.actionsoft.apps.dict",
  "keydict": "GB.COUNTRY",
  "filterField": "",
  "filterMethod": "",
  "filterValue": "",
  "showFilterField": false,
  "codeRule": "",
  "type": "KEYDICT",
  "name": "关联字典",
  "config": {}
}
```

- `dictAppId`：字典所属应用。平台内置基础字典为 `com.actionsoft.apps.dict`，自定义应用填自己的 appId；
- `keydict`：字典 key；
- `codeRule`：选中字典后由设计器带出的编码规则，可为空串；
- `filterField` / `filterMethod` / `filterValue` / `showFilterField`：按字典字段过滤，不启用时为空串和 `false`；
- 完整字段示例（含外层组件配置）见第 4 节的 `AWSUI.ComboBox`。
- 6.3GA 字典的创建、维护和回读见[基础字典建模](../数据/数据字典.md)。

### 3.3 SQL

```json
{
  "dbsource": "local",
  "sqlselect": "SELECT CODE, NAME FROM BO_EU_EXAMPLE WHERE ISEND=1",
  "sqlget": "CODE",
  "sqlshow": "NAME",
  "type": "SQL",
  "valueTrans": "",
  "name": "SQL数据",
  "sqlFieldIsChange": false,
  "config": {}
}
```

- `dbsource` 为 `local` 时使用平台数据源，其他值为 CC 数据源 id；
- `sqlget` 是取值字段，`sqlshow` 是显示字段；
- `valueTrans` 用于值转换，没有时为空串；
- `Textarea` 的模板默认 `dataSource.type` 就是 `SQL`，这是平台默认值，不是笔误。

### 3.4 关联表单 `RELATEFORM`

```json
{
  "formDataSetting": {
    "formItems": [
      { "id": "<formId>", "name": "源表单", "appId": "<appId>" }
    ],
    "joins": [],
    "filters": [],
    "orders": []
  },
  "dataSetLocationValue": {
    "boId": "<boDefId>",
    "boField": "CODE",
    "formId": "<formId>",
    "boName": "BO_EU_SOURCE",
    "formName": "源表单",
    "columnType": "TEXT"
  },
  "dataSetLocationShowValue": {},
  "type": "RELATEFORM",
  "name": "关联表单",
  "fields": [],
  "config": {}
}
```

结构取自 7.1 GA 的 `AIFormUtil.getDataSource` 关联表单分支；实际保存时 `formDataSetting`
里的联表、过滤和排序会随设计器选择变化。

### 3.5 其他数据源类型

| `type` | 含义 | 说明 |
|---|---|---|
| `CCDATASERVICE` | 数据服务 | 含 `dataService`、`dataServiceType`、`dataSetLocation*` 等 |
| `ASLP` | ASLP 数据服务 | 同上，另有 `aslpName` |
| `DATAFLOW` | 数据流 | 设计器生成 |
| `JSON` | 外部 JSON 数据 | 含 `jsonDataSource`、`jsonKey`、`jsonValue`、`jsonRoot`、`URLParams`、`cascadeParams` 等 |
| `AIAUTOMATION` | AI 自动化 | 设计器生成 |

这些类型字段多且随版本变化，建议从设计器保存后导出实样，不要手写。

## 4. 各组件默认配置

以下 JSON 按组件 ID 分组，内容为模板原样输出（缩进仅为便于阅读）。
示例中的 `boDefName`、`boTitle`、`formId`、`id` 等是模板内置占位值，实际使用前必须替换。

### 4.0 组件与默认数据源速查

| 组件 ID | 默认 `label` | 默认 `dataSource.type` |
|---|---|---|
| `AWSUI.Text` | 单行 | NORMAL |
| `AWSUI.Textarea` | 多行 | SQL |
| `AWSUI.Number` | 数值 | — |
| `AWSUI.Currency` | 货币 | — |
| `AWSUI.ComboBox` | 列表 | NORMAL |
| `AWSUI.RadioGroups` | 单选组 | NORMAL |
| `AWSUI.CheckboxGroups` | 复选组 | NORMAL |
| `AWSUI.File` | 附件 | — |
| `AWSUI.Date` | 日期 | — |
| `AWSUI.Time` | 时间 | — |
| `AWSUI.DateTime` | 日期时间 | — |
| `AWSUI.HTMLEditor` | 高级排版 | — |
| `AWSUI.Slider` | 滑杆 | — |
| `AWSUI.Rating` | 打分 | — |
| `AWSUI.SwitchButton` | 开关 | — |
| `AWSUI.Phone` | 手机号 | — |
| `AWSUI.Mail` | 邮箱 | — |
| `AWSUI.Link` | 链接 | — |
| `AWSUI.IDCard` | 身份证号 | — |
| `AWSUI.Address` | 地址簿 | — |
| `AWSUI.AddressUser` | 人员 | — |
| `AWSUI.AddressDepartment` | 部门 | — |
| `AWSUI.AddressCompany` | 组织 | — |
| `AWSUI.AddressRole` | 角色 | — |
| `AWSUI.AddressPosition` | 岗位 | — |
| `AWSUI.AddressTeam` | 群组 | — |
| `AWSUI.GridDictionary` | 关联选择 | — |
| `AWSUI.RelatedQuery` | 关联查询 | — |
| `AWSUI.TreeDictionary` | 树形选择 | — |
| `AWSUI.FlatDictionary` | 分类选择 | — |
| `AWSUI.RelatedProcessTask` | 关联任务 | — |
| `AWSUI.CommonTable` | — | — |
| `AWSUI.AjaxTable` | — | — |
| `AWSUI.MultiColumnTable` | — | — |
| `AWSUI.TreeTable` | — | — |
| `AWSUI.GanttTable` | — | — |
| `AWSUI.Words.title` | — | — |
| `AWSUI.Words` | — | — |
| `AWSUI.ApplyUser` | — | — |
| `AWSUI.DocumentHeader` | — | — |
| `AWSUI.Words.blank` | — | — |
| `AWSUI.Layout-tab` | — | — |
| `AWSUI.Layout-collapse` | — | — |
| `AWSUI.Layout-block` | — | — |
| `AWSUI.EmbeddedURL` | — | — |
| `AWSUI.BizNo` | 流水号 | — |
| `AWSUI.AddressSelector` | 省市县 | — |
| `AWSUI.XCode` | 字段二维码 | — |
| `AWSUI.FormXCode` | — | — |
| `AWSUI.Button2` | — | — |
| `AWSUI.hwsignature2` | 手写签批 | — |
| `AWSUI.LogoPhoto` | 图片标识 | — |
| `AWSUI.milestone` | 流程里程碑 | — |
| `AWSUI.BOAC` | 自定义权限 | — |
| `AWSUI.ProcessDefScope` | 流程清单 | — |
| `AWSUI.FormDataHistory` | — | — |
| `AWSUI.MobileLocation` | 定位 | — |
| `AWSUI.FieldTable` | — | — |

### 4.1 常规输入类

#### `AWSUI.Text`（单行）

```json
{
  "label": "单行",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "prefix": {
    "icon": "",
    "color": ""
  },
  "suffix": {
    "icon": "",
    "color": ""
  },
  "prepend": "",
  "append": "",
  "extendType": "text",
  "barCode": false,
  "scanCodeAutoSubmit": false,
  "search": "0",
  "pageSize": "100",
  "dataSource": {
    "type": "NORMAL"
  },
  "uiTypeUrlHttp": "none",
  "uiTypeUrlOpenObj": "newwindow",
  "minLength": null,
  "maxLength": null,
  "limitNumber": false,
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.Textarea`（多行）

> 模板默认数据源为 `SQL`，这是平台默认值，不是笔误。

```json
{
  "label": "多行",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "listHeight": "100",
  "autoHeight": true,
  "lineFeed": false,
  "quickKey": false,
  "fnKey1": false,
  "fnKey2": true,
  "fnKey3": false,
  "key": "",
  "search": "0",
  "pageSize": "100",
  "dataSource": {
    "type": "SQL"
  },
  "minLength": null,
  "maxLength": null,
  "remainingWords": false,
  "limitNumber": false,
  "limitHeight": false,
  "barCode": false
}
```

#### `AWSUI.Number`（数值）

```json
{
  "content": "",
  "label": "数值",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "isShowZero": "0",
  "autoZero": false,
  "scientificCounting": false,
  "keepDecimal": "1",
  "minLength": null,
  "maxLength": null,
  "numScope": {
    "min": "",
    "max": ""
  },
  "prefix": {
    "icon": "",
    "color": ""
  },
  "suffix": {
    "icon": "",
    "color": ""
  },
  "prepend": "",
  "append": "",
  "format": [],
  "limitNumber": false,
  "barCode": false
}
```

#### `AWSUI.Currency`（货币）

```json
{
  "content": "",
  "label": "货币",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "isShowZero": "0",
  "currencySymbol": "￥",
  "symbol": "￥",
  "numScope": {
    "min": "",
    "max": ""
  },
  "append": "",
  "format": [],
  "limitNumber": false
}
```

#### `AWSUI.HTMLEditor`（高级排版）

```json
{
  "label": "高级排版",
  "disabled": false,
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "isAdvance": false,
  "isPasteplain": false,
  "isSupportUpFile": true,
  "isSupportUpImg": true,
  "isWaterMark": true,
  "isCompress": true,
  "htmlHeight": "200",
  "htmlWidth": "",
  "waterMarkFlag": "",
  "compressFlag": ""
}
```

#### `AWSUI.Phone`（手机号）

```json
{
  "label": "手机号",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "请填写手机号",
  "width": "100%",
  "suffix": {
    "icon": "&#xe76f;",
    "color": "#666666"
  },
  "extendType": "phone"
}
```

#### `AWSUI.Mail`（邮箱）

```json
{
  "label": "邮箱",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "请填写邮箱地址",
  "width": "100%",
  "suffix": {
    "icon": "&#xe780;",
    "color": "#666666"
  },
  "extendType": "mail"
}
```

#### `AWSUI.Link`（链接）

```json
{
  "label": "链接",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "请填写链接地址",
  "width": "100%",
  "extendType": "url",
  "suffix": {
    "icon": "&#xe7d7;",
    "color": "#666666"
  },
  "uiTypeUrlHttp": "none",
  "uiTypeUrlOpenObj": "newwindow"
}
```

#### `AWSUI.IDCard`（身份证号）

```json
{
  "label": "身份证号",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "请填写身份证号码",
  "width": "100%",
  "suffix": {
    "icon": "&#xe971;",
    "color": "#666666"
  },
  "extendType": "id-card"
}
```

### 4.2 选择、字典与业务编码

#### `AWSUI.ComboBox`（列表）

> 默认数据源为 `NORMAL`；绑定基础字典时把 `dataSource` 换成 3.2 节的 `KEYDICT` 对象。

```json
{
  "label": "列表",
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "dataSource": {
    "type": "NORMAL"
  },
  "placeholder": "",
  "exportDataValidity": true,
  "isRM": false,
  "Rwidth": "",
  "Rheight": "",
  "fontSize": "",
  "isMilestone": false,
  "showMaxNum": "",
  "overCol": "#1CB789",
  "curCol": "#0494D1",
  "notStartCol": "#E0E0E0",
  "overFontCol": "#FFFFFF",
  "curFontCol": "#FFFFFF",
  "notStartFontCol": "#000000",
  "isAdvance": true,
  "separator": ",",
  "multiple": true,
  "resultsSearch": true,
  "colorSwitchInfo": [],
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.RadioGroups`（单选组）

> 默认数据源为 `NORMAL`；绑定基础字典时把 `dataSource` 换成 3.2 节的 `KEYDICT` 对象。

```json
{
  "label": "单选组",
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "dataSource": {
    "type": "NORMAL"
  },
  "num": "5",
  "readonlyDisplayAll": false,
  "exportDataValidity": true,
  "isRM": false,
  "Rwidth": "",
  "Rheight": "",
  "fontSize": "",
  "isMilestone": false,
  "showMaxNum": "",
  "overCol": "#1CB789",
  "curCol": "#0494D1",
  "notStartCol": "#E0E0E0",
  "overFontCol": "#FFFFFF",
  "curFontCol": "#FFFFFF",
  "notStartFontCol": "#000000",
  "selectMode": "1",
  "direction": "horizontal",
  "interactiveMode": "common",
  "colorSwitchInfo": []
}
```

#### `AWSUI.CheckboxGroups`（复选组）

> 默认数据源为 `NORMAL`；绑定基础字典时把 `dataSource` 换成 3.2 节的 `KEYDICT` 对象。

```json
{
  "label": "复选组",
  "disabled": false,
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "dataSource": {
    "type": "NORMAL"
  },
  "num": "5",
  "readonlyDisplayAll": false,
  "separator": ",",
  "selectMode": "1",
  "multiple": true,
  "direction": "horizontal",
  "colorSwitchInfo": []
}
```

#### `AWSUI.GridDictionary`（关联选择）

6.3GA SQL 数据集、列与回填映射，以及扁平组件配置见[网格字典建模](网格字典建模.md)。

```json
{
  "label": "关联选择",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "dicTitle": "",
  "width": "100%",
  "maxlength": null,
  "mode": "dialog",
  "dictionryName": "",
  "dictionaryNameInfo": {
    "appId": ""
  },
  "multiple": false,
  "clearData": false,
  "separator": ",",
  "clearField": "",
  "prefix": {
    "icon": "",
    "color": ""
  },
  "suffix": {
    "icon": "",
    "color": ""
  },
  "prepend": "",
  "append": "",
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.TreeDictionary`（树形选择）

```json
{
  "label": "树形选择",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "prefix": {
    "icon": "&#xe974;",
    "color": "#666666"
  },
  "suffix": {
    "icon": "&#xe974;",
    "color": "#666666"
  },
  "treeStructure": "parentChild",
  "treeNoField": "",
  "treeNoFieldTmp": [
    ""
  ],
  "parentField": "",
  "parentFieldTmp": [
    ""
  ],
  "subField": "",
  "subFieldTmp": [
    ""
  ],
  "leafField": "",
  "leafFieldTmp": [
    ""
  ],
  "leafS": "eql",
  "leafValue": "",
  "dataSource": {
    "type": ""
  },
  "searchValue": "",
  "openCustomFillBack": false,
  "customFillBack": [
    {
      "field": "",
      "fieldTmp": [
        ""
      ],
      "fillBackField": ""
    }
  ],
  "fileName": "",
  "fileNameTmp": [],
  "mappingRuleLeaf": true,
  "mappingRuleLeafDisabled": false,
  "mappingRuleParent": true,
  "mappingRuleParentDisabled": false,
  "mappingRuleCondition": [
    {
      "field": "",
      "fieldTmp": [
        ""
      ],
      "condition": "eql",
      "value": ""
    }
  ],
  "multiselect": false,
  "separator": ",",
  "checkInherit": true,
  "allPath": false,
  "allPathSeparator": "/",
  "isDisplayIcon": false,
  "commonIconCode": {
    "icon": "&#xe72f;",
    "color": "#666666"
  },
  "expandIconCode": {
    "icon": "&#xe632;",
    "color": "#666666"
  },
  "collapseIconCode": {
    "icon": "&#xe748;",
    "color": "#666666"
  },
  "vueVersion": true,
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.FlatDictionary`（分类选择）

```json
{
  "label": "分类选择",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "dataSource": {
    "type": ""
  },
  "width": "100%",
  "maxlength": null,
  "mode": "dialog",
  "dbsource": "",
  "sqlselect": "",
  "sqlget": "",
  "sqlshow": "",
  "valueTrans": "",
  "dictAppId": "",
  "keydict": "",
  "showFilterField": false,
  "filterField": "",
  "filterMethod": "",
  "filterValue": "",
  "codeRule": "",
  "prefix": {
    "icon": "",
    "color": ""
  },
  "prepend": "",
  "append": "",
  "suffix": {
    "icon": "&#xe7c3;",
    "color": "#666666"
  },
  "multiselect": false,
  "separator": ",",
  "formDataSetting": {},
  "boDataSetting": {},
  "mainClassify": [],
  "subClassify": [],
  "columList": [],
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.RelatedQuery`（关联查询）

```json
{
  "label": "关联查询",
  "content": "",
  "dataSource": {
    "type": ""
  },
  "dataCount": "1",
  "displayMode": "field",
  "displayFields": [],
  "columnNum": "1",
  "mobileParams": {
    "layoutC1": "",
    "layoutC2": "",
    "layoutC3": [],
    "layoutC4": ""
  },
  "gridSetting": {
    "componentId": "AWSUI.RelatedQuery",
    "title": "",
    "width": "",
    "height": "",
    "dlgWidth": "",
    "dlgHeight": "",
    "displayTitle": true
  },
  "allDataSourceFields": [],
  "hrefSelect": false,
  "hrefSelVal": "mainForm",
  "sourceFieldVal": "",
  "formModelId": "",
  "relateFieldVal": "",
  "stateVal": "commonState",
  "winPosition": "newWin",
  "barTitle": "",
  "barWidth": "70%",
  "urlVal": ""
}
```

#### `AWSUI.BizNo`（流水号）

```json
{
  "label": "流水号",
  "clearable": true,
  "width": "100%",
  "isReset": false,
  "triggerEvent": 1,
  "autoNumRuleFormatList": [
    {
      "type": "autoNum",
      "index": 0,
      "value": {
        "padStart": "1",
        "padLen": "5",
        "varName": "no"
      }
    }
  ],
  "position": "left"
}
```

#### `AWSUI.XCode`（字段二维码）

```json
{
  "label": "字段二维码",
  "codeType": "bCode",
  "gridShowType": "img",
  "showType": "0",
  "copyType": "1",
  "width": "100",
  "height": "100",
  "codeInfo": "",
  "qrCodeInfo": ""
}
```

#### `AWSUI.FormXCode`

```json
{
  "width": "100%",
  "size": "100",
  "position": "left",
  "acListSize": 0,
  "accessScope": "1",
  "opType": "1",
  "advancedList": [],
  "content": ""
}
```

### 4.3 日期、数值反馈与开关

#### `AWSUI.Date`（日期）

```json
{
  "label": "日期",
  "disabled": false,
  "clearable": true,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "minDate": "",
  "maxDate": "",
  "showType": "singleCalendar",
  "showDayOfWeek": false,
  "dwfmt": "(EE)",
  "weekRange": [],
  "dateLimit": false,
  "weekLimit": false
}
```

#### `AWSUI.Time`（时间）

```json
{
  "label": "时间",
  "disabled": false,
  "clearable": true,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "dateFmt": "HH:mm:ss",
  "timeLimit": false,
  "minTime": "",
  "maxTime": ""
}
```

#### `AWSUI.DateTime`（日期时间）

```json
{
  "label": "日期时间",
  "disabled": false,
  "clearable": true,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "minDate": "",
  "maxDate": "",
  "showType": "singleCalendar",
  "showDayOfWeek": false,
  "dwfmt": "(EE)",
  "dateFmt": "yyyy-MM-dd HH:mm:ss",
  "weekRange": [],
  "dateLimit": false,
  "weekLimit": false,
  "timeLimit": false,
  "minTime": "",
  "maxTime": ""
}
```

#### `AWSUI.Slider`（滑杆）

```json
{
  "disabled": false,
  "label": "滑杆",
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "direction": "h",
  "min": "0",
  "max": "100",
  "minIncrement": 1,
  "unit": "",
  "unitFontsize": 12,
  "unitColor": "#666",
  "isEvent": false,
  "suffixLimit": true,
  "unitFontStyle": [],
  "activeColor": "blue"
}
```

#### `AWSUI.Rating`（打分）

```json
{
  "label": "打分",
  "disabled": false,
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "starCount": "5",
  "starScore": "2",
  "isShowScore": true
}
```

#### `AWSUI.SwitchButton`（开关）

```json
{
  "label": "开关",
  "disabled": false,
  "readonly": false,
  "defaultValue": "",
  "width": "100%",
  "maxlength": null,
  "dataType": "yesflag",
  "openText": "",
  "closeText": "",
  "Color": "#287ff4",
  "secondColor": "#d1d4da",
  "onColor": "#393B3B",
  "offColor": "#7a7a7a",
  "jackColor": "#ffffff",
  "fontSize": "13",
  "switchWidth": "80",
  "switchHeight": "20",
  "storeFlag": "0",
  "customVal": "1|0",
  "size": "20"
}
```

### 4.4 组织、地址与人员

#### `AWSUI.Address`（地址簿）

```json
{
  "label": "地址簿",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "user",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "user",
  "range": "department",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressUser`（人员）

```json
{
  "label": "人员",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "user",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "user",
  "range": "department",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressDepartment`（部门）

```json
{
  "label": "部门",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "dept",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "dept",
  "range": "department",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressCompany`（组织）

```json
{
  "label": "组织",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "company",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "company",
  "range": "department",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressRole`（角色）

```json
{
  "label": "角色",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "role",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "role",
  "range": "role",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressPosition`（岗位）

```json
{
  "label": "岗位",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "position",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "position",
  "range": "position",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressTeam`（群组）

```json
{
  "label": "群组",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "addressType": "team",
  "isLiveSearch": true,
  "isAdvMode": true,
  "leafType": "team",
  "range": "team",
  "choiceType": "multiple",
  "sourceField": "",
  "targetField": "",
  "deptRange": "all",
  "delimiter": ",",
  "separator": ",",
  "advancedConfig": false,
  "isDisplayMap": false,
  "selectUserRange": false,
  "selectCompanyRange": false,
  "customSource": false,
  "layerFrom": "",
  "companyList": "",
  "layerTo": ""
}
```

#### `AWSUI.AddressSelector`（省市县）

```json
{
  "label": "省市县",
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "placeholder": "",
  "width": "100%",
  "maxlength": null,
  "type": "3",
  "provinceBackField": "",
  "cityBackField": "",
  "detailAddress": "0",
  "detailAddressBackField": "",
  "map": "0",
  "aMapKey": "",
  "longLatBackField": "",
  "defaultLocation": "0"
}
```

#### `AWSUI.ApplyUser`

```json
{
  "width": "100%",
  "defaultIcon": {
    "icon": "&#xe603;",
    "color": "#e6e8ea"
  },
  "userPortrait": "@userPhoto(@processCreateUser)",
  "userName": "@userName(@processCreateUser)",
  "info": "@companyName(process)/@departmentPathName(process)",
  "time": "@processCreateTime",
  "userNameColor": "#333333",
  "infoColor": "#7D848D",
  "timeColor": "#7D848D",
  "isShadow": true
}
```

### 4.5 附件、签章与图片

#### `AWSUI.File`（附件）

```json
{
  "label": "附件",
  "readonly": false,
  "width": "100%",
  "uploadField": "CREATEUSER,CREATEDATE,FILESIZE",
  "fileClassificationList": "",
  "manualSort": false,
  "sortField": "CREATEDATE",
  "sortType": "asc",
  "fileCount": null,
  "fileMaxSize": null,
  "uiType": "anyFile",
  "imgMode": "imgList",
  "thumbnailSize": "medium",
  "hideInfo": true,
  "autoPlay": false,
  "noFileTypeFormat": "",
  "fileTypeFormat": "doc,docx,wps,xls,xlsx,et,ppt,pptx,dps,pdf,txt",
  "imageTypeFormat": "gif,jpg,jpeg,png,bmp,tif,pcx,tga,eps,wmf,emf,dxf,svg,psd,jpeg2000,tiff,mp4",
  "moreFileTypeFormat": "",
  "thumbnail": false,
  "ifWaterOriginalDc": true,
  "ifCamera": false,
  "timeLimit": "",
  "isCompressMark": false,
  "waterMarkFlag": "",
  "waterMarkPosition": "leftbottom",
  "waterMarkFontStyle": [],
  "waterMarkFontSize": "",
  "waterMarkFontColor": "#666",
  "waterMarkFontFamily": "",
  "compressFlag": "350px",
  "canPreviewOfficeFlag": false,
  "disabledDownload": false,
  "fileWatermark": "",
  "filewaterMarkFontStyle": [],
  "fileWatermarkFont": "",
  "fileWatermarkFontColor": "#666",
  "fileWatermarkFontFamily": "",
  "isEncrypt": true,
  "watermark": "daka",
  "aMapKey": "",
  "securityJsCode": "",
  "wpsAppId": "",
  "wpsAppKey": "",
  "waterMarkTemplateData": {}
}
```

#### `AWSUI.hwsignature2`（手写签批）

```json
{
  "label": "手写签批",
  "writeWay": "handwrite",
  "lineColor": "#000000",
  "thickness": 2,
  "inputAreaSize": "宽800px*高368px",
  "showSignData": false,
  "formatData": "yyyy-MM-dd",
  "showSignerInfo": false,
  "infoFormat": "name",
  "advice": false,
  "nullIsSave": false,
  "isMultiVisible": true,
  "sortWay": "byOrganization"
}
```

#### `AWSUI.LogoPhoto`（图片标识）

```json
{
  "label": "图片标识",
  "url": "",
  "pic_width": "200",
  "pic_height": "200",
  "pic_title": "图片设置"
}
```

### 4.6 表格类

#### `AWSUI.CommonTable`

```json
{
  "pageLimit": "",
  "conditionControl": [],
  "orderBy": [],
  "summaryControl": [],
  "dictionaryFileName": [],
  "hiddenHead": false,
  "boDefName": "BO_EU_1677720915505",
  "boTitle": "表单规则明细4",
  "bofrom": "",
  "columnModel": [],
  "gridSetting": {
    "componentId": "AWSUI.CommonTable",
    "renderType": "common",
    "title": "",
    "width": "",
    "height": "",
    "dlgWidth": "",
    "dlgHeight": "",
    "gridStyle": "bordered",
    "gridOpenMode": "dialog",
    "gridSideWidth": "",
    "gridSideMode": false,
    "displayTitle": true,
    "mobileParams": {
      "layoutType": "field",
      "layoutA1": "",
      "layoutB1": "",
      "layoutB2": "",
      "layoutC1": "",
      "layoutC2": "",
      "layoutC3": [],
      "layoutC4": "",
      "layoutD": []
    },
    "toolbar": {
      "default": true,
      "generalBtn": [
        {
          "function": "Grid_Btn_Add",
          "icon": "",
          "iconColor": "",
          "isSaveMain": false,
          "iconCode": "",
          "style": "",
          "cls": "blue",
          "label": "新增",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Add",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "primary",
          "display": true
        },
        {
          "function": "Grid_Btn_Remove",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "red hide",
          "label": "删除",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Remove",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "danger",
          "display": true
        },
        {
          "function": "Grid_Btn_ExportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导出",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ExportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_Btn_ImportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ImportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_ReferenceEntry",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "参考录入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_ReferenceEntry",
          "position": "left",
          "type": "",
          "group": "",
          "btnType": "",
          "display": false,
          "open": false
        }
      ],
      "customBtn": [
        {
          "name": "自定义按钮(工具条左侧)",
          "list": [],
          "type": "toolbarLeft"
        },
        {
          "name": "自定义按钮(工具条右侧)",
          "list": [],
          "type": "toolbarRight"
        },
        {
          "name": "自定义按钮(悬浮记录右侧)",
          "list": [],
          "type": "suspendRight"
        }
      ]
    }
  }
}
```

#### `AWSUI.AjaxTable`

```json
{
  "boDefName": "BO_EU_1677720915505",
  "boTitle": "表单规则明细4",
  "columnModel": [],
  "pageLimit": "",
  "conditionControl": [],
  "orderBy": [],
  "summaryControl": [],
  "dictionaryFileName": [],
  "hiddenHead": false,
  "bofrom": "",
  "gridSetting": {
    "componentId": "AWSUI.AjaxTable",
    "renderType": "grid",
    "title": "",
    "width": "",
    "height": "",
    "gridStyle": "bordered",
    "displayTitle": true,
    "wrap": false,
    "columnResizable": false,
    "freezeCols": "",
    "addSort": "bottom",
    "mobileParams": {
      "layoutType": "field",
      "layoutA1": "",
      "layoutB1": "",
      "layoutB2": "",
      "layoutC1": "",
      "layoutC2": "",
      "layoutC3": [],
      "layoutC4": "",
      "layoutD": []
    },
    "toolbar": {
      "default": true,
      "generalBtn": [
        {
          "function": "Grid_Btn_Refresh",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "刷新",
          "id": "FormGridTB_12f96682-cfb2-4222-9f2c-c2009d826a59_Btn_Refresh",
          "position": "left",
          "type": "button",
          "group": "refresh",
          "display": true
        },
        {
          "function": "Grid_Btn_Add",
          "icon": "",
          "iconColor": "",
          "isSaveMain": false,
          "iconCode": "",
          "style": "",
          "cls": "blue",
          "label": "新增",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Add",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "primary",
          "display": true
        },
        {
          "function": "Grid_Btn_Save",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "保存",
          "id": "FormGridTB_8e53f313-a2a7-429a-afea-d6647d26bde9_Btn_Save",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "",
          "display": true
        },
        {
          "function": "Grid_Btn_Remove",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "red hide",
          "label": "删除",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Remove",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "danger",
          "display": true
        },
        {
          "function": "Grid_Btn_ExportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导出",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ExportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_Btn_ImportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ImportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_ReferenceEntry",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "参考录入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_ReferenceEntry",
          "position": "left",
          "type": "",
          "group": "",
          "btnType": "",
          "display": false,
          "open": false
        }
      ],
      "customBtn": [
        {
          "name": "自定义按钮(工具条左侧)",
          "list": [],
          "type": "toolbarLeft"
        },
        {
          "name": "自定义按钮(工具条右侧)",
          "list": [],
          "type": "toolbarRight"
        },
        {
          "name": "自定义按钮(悬浮记录右侧)",
          "list": [],
          "type": "suspendRight"
        }
      ]
    }
  }
}
```

#### `AWSUI.MultiColumnTable`

```json
{
  "boDefName": "BO_EU_1677720915505",
  "boTitle": "表单规则明细4",
  "columnModel": [],
  "pageLimit": "",
  "conditionControl": [],
  "orderBy": [],
  "summaryControl": [],
  "dictionaryFileName": [],
  "hiddenHead": false,
  "bofrom": "",
  "gridSetting": {
    "componentId": "AWSUI.MultiColumnTable",
    "renderType": "multicolumn",
    "title": "",
    "dlgWidth": "",
    "dlgHeight": "",
    "gridOpenMode": "dialog",
    "gridSideWidth": "",
    "gridSideMode": false,
    "displayTitle": true,
    "rowSetting": [],
    "summaryInfo": "",
    "toolbar": {
      "default": true,
      "generalBtn": [
        {
          "function": "Grid_Btn_Add",
          "icon": "",
          "iconColor": "",
          "isSaveMain": false,
          "iconCode": "",
          "style": "",
          "cls": "blue",
          "label": "新增",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Add",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "primary",
          "display": true
        },
        {
          "function": "Grid_Btn_Remove",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "red hide",
          "label": "删除",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Remove",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "danger",
          "display": true
        },
        {
          "function": "Grid_Btn_ExportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导出",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ExportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_Btn_ImportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ImportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_ReferenceEntry",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "参考录入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_ReferenceEntry",
          "position": "left",
          "type": "",
          "group": "",
          "btnType": "",
          "display": false,
          "open": false
        }
      ],
      "customBtn": [
        {
          "name": "自定义按钮(工具条左侧)",
          "list": [],
          "type": "toolbarLeft"
        },
        {
          "name": "自定义按钮(工具条右侧)",
          "list": [],
          "type": "toolbarRight"
        }
      ]
    }
  }
}
```

#### `AWSUI.TreeTable`

```json
{
  "boDefName": "BO_EU_1677720915505",
  "boTitle": "表单规则明细4",
  "columnModel": [],
  "pageLimit": "",
  "conditionControl": [],
  "orderBy": [],
  "summaryControl": [],
  "dictionaryFileName": [],
  "hiddenHead": false,
  "bofrom": "",
  "gridSetting": {
    "componentId": "AWSUI.TreeTable",
    "renderType": "tree",
    "title": "",
    "width": "",
    "height": "",
    "dlgWidth": "",
    "dlgHeight": "",
    "gridStyle": "bordered",
    "gridOpenMode": "dialog",
    "gridSideWidth": "",
    "gridSideMode": false,
    "displayTitle": true,
    "expandAll": false,
    "isDisplayIcon": false,
    "iconCode": "",
    "commonIconCode": {
      "icon": "&#xe72f;",
      "color": "#666666"
    },
    "expandIconCode": {
      "icon": "&#xe632;",
      "color": "#666666"
    },
    "collapseIconCode": {
      "icon": "&#xe748;",
      "color": "#666666"
    },
    "iconSchema": "",
    "isDisplayLine": false,
    "treeNode": "",
    "parentField": "",
    "subField": "",
    "treeStructure": "parentChild",
    "treeNoField": "",
    "mobileParams": {
      "layoutType": "field",
      "layoutA1": "",
      "layoutB1": "",
      "layoutB2": "",
      "layoutC1": "",
      "layoutC2": "",
      "layoutC3": [],
      "layoutC4": "",
      "layoutD": []
    },
    "toolbar": {
      "default": true,
      "generalBtn": [
        {
          "function": "Grid_Btn_Add",
          "icon": "",
          "iconColor": "",
          "isSaveMain": false,
          "iconCode": "",
          "style": "",
          "cls": "blue",
          "label": "新增",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Add",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "primary",
          "display": true
        },
        {
          "function": "Grid_Btn_Remove",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "red hide",
          "label": "删除",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Remove",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "danger",
          "display": true
        },
        {
          "function": "Grid_Btn_ExportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导出",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ExportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_Btn_ImportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ImportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_ReferenceEntry",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "参考录入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_ReferenceEntry",
          "position": "left",
          "type": "",
          "group": "",
          "btnType": "",
          "display": false,
          "open": false
        }
      ],
      "customBtn": [
        {
          "name": "自定义按钮(工具条左侧)",
          "list": [],
          "type": "toolbarLeft"
        },
        {
          "name": "自定义按钮(工具条右侧)",
          "list": [],
          "type": "toolbarRight"
        },
        {
          "name": "自定义按钮(悬浮记录右侧)",
          "list": [],
          "type": "suspendRight"
        }
      ]
    }
  }
}
```

#### `AWSUI.GanttTable`

```json
{
  "boDefName": "BO_EU_1677720915505",
  "boTitle": "表单规则明细4",
  "columnModel": [],
  "pageLimit": "",
  "conditionControl": [],
  "orderBy": [],
  "summaryControl": [],
  "dictionaryFileName": [],
  "hiddenHead": false,
  "bofrom": "",
  "gridSetting": {
    "componentId": "AWSUI.GanttTable",
    "renderType": "gantt",
    "title": "",
    "gridOpenMode": "dialog",
    "gridSideWidth": "",
    "gridSideMode": false,
    "dlgWidth": "",
    "dlgHeight": "",
    "displayTitle": true,
    "mobileParams": {
      "layoutType": "field",
      "layoutA1": "",
      "layoutB1": "",
      "layoutB2": "",
      "layoutC1": "",
      "layoutC2": "",
      "layoutC3": [],
      "layoutC4": ""
    },
    "ganttSetting": {
      "modeType": false,
      "filterField": "",
      "roadmapField": "",
      "rowKey": "ID",
      "startDateField": "",
      "endDateField": "",
      "numberField": "",
      "delimiter": ".",
      "dark": false,
      "percent": false,
      "percentField": "",
      "mobileField": "",
      "themes": "#A5D8FF,#C8F4D3,#FFEBCA,#FFE0DA,#C4F6F2,#E6E6FF",
      "isCreate": true,
      "tags": [],
      "gridWidth": "40%",
      "ganttWidth": "calc(60% - 2px)",
      "slider": {
        "alignment": "left",
        "dateFormat": "MM-dd",
        "emptyLabel": "",
        "bgColor": "#A5D8FF,#C8F4D3,#FFEBCA,#FFE0DA,#C4F6F2,#E6E6FF"
      },
      "isForm": true
    },
    "toolbar": {
      "default": true,
      "generalBtn": [
        {
          "function": "Grid_Btn_Add",
          "icon": "",
          "iconColor": "",
          "isSaveMain": false,
          "iconCode": "",
          "style": "",
          "cls": "blue",
          "label": "新增",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Add",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "primary",
          "display": true
        },
        {
          "function": "Grid_Btn_Remove",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "red hide",
          "label": "删除",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_Remove",
          "position": "left",
          "type": "button",
          "group": "db",
          "btnType": "danger",
          "display": true
        },
        {
          "function": "Grid_Btn_ExportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导出",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ExportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_Btn_ImportExcel",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "导入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_Btn_ImportExcel",
          "position": "left",
          "type": "button",
          "group": "iae",
          "btnType": "",
          "display": false
        },
        {
          "function": "Grid_ReferenceEntry",
          "icon": "",
          "iconColor": "",
          "iconCode": "",
          "style": "",
          "cls": "",
          "label": "参考录入",
          "id": "FormGridTB_255f1b50-c1c6-4eac-99e0-b8958b6e75ef_ReferenceEntry",
          "position": "left",
          "type": "",
          "group": "",
          "btnType": "",
          "display": false,
          "open": false
        }
      ],
      "customBtn": [
        {
          "name": "自定义按钮(工具条左侧)",
          "list": [],
          "type": "toolbarLeft"
        },
        {
          "name": "自定义按钮(工具条右侧)",
          "list": [],
          "type": "toolbarRight"
        },
        {
          "name": "自定义按钮(悬浮记录右侧)",
          "list": [],
          "type": "suspendRight"
        }
      ]
    }
  }
}
```

#### `AWSUI.FieldTable`

```json
{
  "gridType": "AWSUI.CommonTable",
  "gridConfigRefId": "a83c692d-e9fd-5fde-8561-f9a6c14b97dc"
}
```

### 4.7 布局与展示

#### `AWSUI.Words.title`

```json
{
  "style": {
    "width": "100%",
    "textAlign": "center",
    "fontSize": "22px",
    "padding": "15px"
  },
  "supportHtml": false,
  "content": "",
  "cls": {
    "title": true
  },
  "extend": {
    "formRowColCls": {
      "awsui-layout-words-title": true
    },
    "formRowColStyle": {}
  },
  "unitFontStyle": [
    "bold"
  ],
  "unitFontsize": 22,
  "color": "#4a5768",
  "textAlign": "center",
  "lineHeight": "66px"
}
```

#### `AWSUI.Words`

```json
{
  "style": {
    "width": "100%"
  },
  "supportHtml": false,
  "content": "",
  "cls": {},
  "extend": {
    "formRowColCls": {
      "awsui-layout-words": true
    },
    "formRowColStyle": {}
  },
  "unitFontStyle": [
    ""
  ],
  "unitFontsize": 14,
  "color": "#646566",
  "textAlign": "left",
  "lineHeight": "40px",
  "wordType": "normal",
  "backgroundColor": "#ffffff",
  "normalHeight": "",
  "seniorContent": "",
  "seniorHeight": "40px",
  "fontSize": "14"
}
```

#### `AWSUI.Words.blank`

```json
{
  "defaultConfig": {
    "placeholder": "请输入内容...",
    "width": "100%",
    "toolbarKeys": [
      "headerSelect",
      "bold",
      "underline",
      "italic",
      "undo",
      "redo"
    ]
  },
  "style": {},
  "splitLineType": "h",
  "banner": true,
  "lineWidth": 10,
  "cls": {},
  "extend": {
    "formRowColCls": {
      "awsui-mobile-layout-words-blank": true
    },
    "formRowColStyle": {}
  },
  "activeTab": "titleDivider",
  "isShowTitle": false,
  "title": "",
  "unitFontStyle": [
    "bold"
  ],
  "unitFontsize": 14,
  "describe": "",
  "lineColor": "#287FF4",
  "color": "#ffffff",
  "backgroundColor": "",
  "dividerStyle": 0,
  "describeValue": "",
  "isParentCollapseUI": false
}
```

#### `AWSUI.Layout-tab`

```json
{
  "type": ""
}
```

#### `AWSUI.Layout-collapse`

```json
{
  "accordion": false
}
```

#### `AWSUI.Layout-block`

```json
{
  "style": {},
  "designHeight": "",
  "showTitle": false,
  "titleContent": "",
  "color": "#287ff4",
  "textAlign": "left",
  "bgColor": "#ffffff",
  "borderShadow": false,
  "unitFontStyle": [],
  "unitFontsize": 22,
  "backgroundColor": "#fff"
}
```

#### `AWSUI.EmbeddedURL`

```json
{
  "width": "100%",
  "height": "500",
  "url": ""
}
```

#### `AWSUI.DocumentHeader`

```json
{
  "with": "100%",
  "portrait": {
    "icon": "&#xe603;",
    "color": "#287ff4"
  },
  "title": "",
  "content": "",
  "desc": "",
  "titleColor": "#333333",
  "contentColor": "#7D848D",
  "descColor": "#7D848D",
  "isShadow": true
}
```

#### `AWSUI.FormDataHistory`

```json
{
  "viewNumber": 10,
  "hideStyleConfig": true
}
```

#### `AWSUI.milestone`（流程里程碑）

```json
{
  "label": "流程里程碑",
  "suffix": {
    "icon": "&#xe888;",
    "color": "#666666"
  },
  "style": {
    "width": "100%",
    "backgroundColor": "#0494D1"
  },
  "hideStyleConfig": true,
  "overCol": "#00AF57",
  "curCol": "#287FF4",
  "notStartCol": "#F0F0F0",
  "overFontCol": "#FFFFFF",
  "curFontCol": "#FFFFFF",
  "notStartFontCol": "#000000",
  "showMaxNum": 5,
  "taskList": [
    {
      "taskDefId": [],
      "taskDefName": [],
      "taskName": ""
    }
  ]
}
```

#### `AWSUI.ProcessDefScope`（流程清单）

```json
{
  "label": "流程清单",
  "width": "100%",
  "hideStyleConfig": true,
  "clearable": false,
  "showTestProcess": true,
  "showStopProcess": false,
  "showOnlineProcess": true,
  "showAllProcess": true,
  "showDWProcess": false,
  "sourceField": [],
  "scopeTargetField": [],
  "processType": "completeProcess",
  "model": false,
  "choiceType": "single",
  "delimiter": " ",
  "perLength": 37,
  "limitCount": 5,
  "maxLimitCount": 50
}
```

#### `AWSUI.RelatedProcessTask`（关联任务）

```json
{
  "label": "关联任务",
  "clearable": false,
  "width": "100%",
  "versionId": [],
  "ccTask": false,
  "eai": false,
  "sad": [],
  "fileName": "",
  "categoryName": "",
  "sourceAppId": "",
  "isSAD": false,
  "hideStyleConfig": true,
  "perLength": 37,
  "limitCount": 5,
  "maxLimitCount": 50
}
```

#### `AWSUI.BOAC`（自定义权限）

```json
{
  "label": "自定义权限"
}
```

#### `AWSUI.Button2`

```json
{
  "disabled": false,
  "clearable": false,
  "readonly": false,
  "defaultValue": "",
  "buttonName": "",
  "textAlign": "left",
  "config": {},
  "customBtnType": "btn",
  "customBtnConfig": {
    "text": "自定义按钮",
    "btnType": "btn"
  }
}
```

#### `AWSUI.MobileLocation`（定位）

```json
{
  "label": "定位",
  "suffix": {
    "icon": "&#xe6ee;"
  },
  "width": "100%",
  "mapKey": "",
  "securityJsCode": "",
  "lnglan": false,
  "showMap": false,
  "fineTuning": false,
  "range": 100,
  "limitRangeFlag": false,
  "limitRange": []
}
```

## 5. 6.3GA–6.4.2 经典设计器的扁平格式

6.3GA MCP 的 `choice` 按下拉、单选、复选分别生成 `AWSUI.ComboBox`、`AWSUI.RadioGroups`、`AWSUI.CheckboxGroups`。示例中的 `setunival` 可以按需配置，MCP 默认 `false`。见[动态目录、基础字典和主子表实测](../../../63ga/mcp/6.3GA选项组件与级联建模.md)。

经典设计器把数据源配置直接写在 `componentSetting` 顶层，不使用嵌套 `dataSource`。
以列表组件绑定基础字典为例：

```json
{
  "placeholder": "",
  "boItemId": "<BOItem id>",
  "isAdvance": false,
  "dataType": "dictKey",
  "dictKey": "GB.COUNTRY",
  "dictkeyField": "",
  "dkFieldS": "",
  "dkFieldValue": "",
  "mode": "common",
  "exportDataValidity": true,
  "setunival": true
}
```

`dataType` 的取值：

| `dataType` | 含义 | 关键键 |
|---|---|---|
| `sampleText` | 常量 | `data`，格式 `值1:显示1\|值2:显示2` |
| `dictKey` | 基础字典 | `dictKey`、`dictkeyField`、`dkFieldS`、`dkFieldValue` |
| `json` | JSON 数据 | `jsonDataSource`、`jsonKey`、`jsonValue`、`jsonTip`、`jsonRoot`、`URLParams`、`cascadeParams` |
| `localJDBC` | 本地 SQL | `data.sql`、`mapping.source`、`display`、`valueTrans` |
| `ccJDBC` | CC 数据源 SQL | `data.id`、`data.sql`、`mapping.source`、`display`、`valueTrans` |

运行时会同时兼容两种历史格式：`FormUIComponentComboBoxImpl.getComboboxSourceByValue`
先判断 `componentSetting.dataSource.type` 是否非空，非空走新版数据映射解析；否则按顶层
`dataType` 走经典分支。因此现场看到两种结构都属正常，不要互相覆盖。

## 6. 维护与校验

1. **升级后重新导出模板**：按本文开头的路径读取 `console.m.form.plus.tpl.ui.default.config.htm`，
   与现有文档做 diff，确认新增/删除/改名的组件和键。
2. **校验 JSON**：组件示例必须能被 `JSON.parse`（或 `python3 -m json.tool`）解析；
   模板本身是单行 JSON，不要手工拼字符串。
3. **组件与配置匹配**：`componentSetting` 的键集合来自对应组件，跨组件复用前先确认键名一致。
4. **保留设计器完整结构**：无法确认平台是否会补齐缺失键时，不要删减默认键；
   以设计器保存后的回读结果为准。
5. **字段级属性不在此文**：`required`、`security`、`showRule`、`columnWidth` 等属于字段外层，
   不在 `componentSetting` 内，详见 `01-建模/平台建模cmd清单.md`。
