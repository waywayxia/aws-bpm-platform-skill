# 前端 JS API 索引

> **版本前提**：本文面向 **> 6.4.2 的 Vue + `formApi` 体系**。
> 目标平台是 **6.3GA–6.4.2**（含 6.4.2）时不要用本文的方法名，改用
> [6.3GA表单前端.md](./6.3GA表单前端.md)：那一区间是 HTML + jQuery + AWSUI，
> 事件靠 `formOnload` / `BO_表名_*` 约定函数名挂载，两者不兼容。

AWS PaaS 前端 API 不是一套可在任意页面通用的全局函数。Agent 编写脚本前必须先判断代码运行在表单、数据视图、门户还是数据大屏，再选择对应的 API 对象；模块名称相同不代表对象可以跨场景混用。

本文是选型和方法速查入口，不复制官方的全部参数对象。实现复杂对话框、子表操作或页面跳转前，应继续打开文末对应的官方方法页核对目标版本签名。

需要修改组件自身配置属性，而不是取值、赋值、只读、隐藏或必填状态时，参见 [表单组件运行时属性.md](./表单组件运行时属性.md)。这部分官网未提供 API，必须使用已验证的项目实测写法。

## 1. 先判断运行场景

| 运行场景 | API 根对象 | 主要能力 |
|---|---|---|
| 表单页面、字段规则、表单按钮或表单事件 | `formApi` | 主表、子表、父表、流程、任务、校验和消息 |
| 数据视图按钮、点击规则或工具栏事件 | `DWApi` | 表格、数据、页签、页面行为和消息 |
| 门户管理扩展事件 | `portalApi` | 门户组件、门户页签、消息和环境工具 |
| 数据大屏事件 | `window.DataVApi` | 大屏消息、请求、公式和环境工具 |

作用域规则：

- 在表单模型脚本中，`this` 相当于 `formApi`；从其他页面调用时显式写 `formApi`。
- 在视图模型脚本中，`this` 相当于 `DWApi`；从其他页面调用时显式写 `DWApi`。
- 门户使用 `portalApi`，不要替换为 `formApi` 或 `DWApi`。
- 数据大屏总览统一给出 `window.DataVApi`。官方正文个别示例还出现 `this.DataVApi.api.*`，这是运行上下文差异；在目标大屏事件中确认实际注入对象，不要自行统一。

推荐显式写根对象，尤其是回调、Promise、定时器和嵌套函数中，避免 JavaScript 的 `this` 已发生变化：

```js
const amount = formApi.ui("AMOUNT").getVal();
DWApi.grid("ORDER_LIST").refreshGridData();
portalApi.feedback.info("加载完成");
window.DataVApi.feedback.info("刷新完成");
```

## 2. Form API

### 2.1 主表字段：`formApi.ui("字段名")`

| 方法 | 返回 | 用途 |
|---|---|---|
| `getVal()` | `any` | 读取字段值 |
| `setVal(newVal, newDisplayVal?, isChange?, isEmit?)` | `void` | 设置值、显示值，并决定是否触发 change 和表单联动 |
| `getStatus()` | `{ display, readonly, required }` | 读取显示、只读、必填状态 |
| `isExist()` / `isVisible()` | `boolean` | 判断字段存在或可见 |
| `setReadOnly(value?)` | `void` | 设置或取消只读，默认 `true` |
| `setHidden(value?)` | `void` | 隐藏或显示，默认 `true` |
| `setRequired(value?)` | `void` | 设置或取消必填，默认 `true` |
| `locate()` / `refresh()` | `void` | 定位字段或刷新字段 UI |
| `validate()` | `Promise<void>` | 校验字段；通过时 resolve，失败时 reject |
| `trigger("change", isFormRule, uiVal)` | `void` | 手动触发字段 change 计算规则 |

先用 `isExist()` 再调用其他方法；字段不存在时继续调用会产生空指针错误。change 事件中，列表、关联选择、关联查询、树表选择、分类选择和关联任务等字段的 `getVal()` 可能仍是旧值，应以 `eventContext.value` 取得变化后的值。

官网方法清单之外，项目实测中大部分字段组件可通过 `formApi.ui("字段名").getInstance()` 取得 Vue 组件实例，再通过实例的 `$.vnode.el` 或 `$el` 定位 DOM。PC 使用 Element Plus，移动端使用 Vant，实例和 DOM 结构不可跨端照搬。完整约束见 [表单组件运行时属性.md](./表单组件运行时属性.md)。

`setVal()` 的 `isChange` 与 `isEmit` 会影响事件和联动链，不能默认全部开启。在当前字段 change 事件里回写自身时，官方示例使用延迟且关闭再次触发，防止递归：

```js
setTimeout(() => {
  formApi.ui("AMOUNT").setVal(newValue, undefined, false, false);
});
```

### 2.2 子表：`formApi.grid("子表名")`

子表 API 分为行、列/单元格和整表三层：

| 层级 | 常用方法 | 说明 |
|---|---|---|
| 行 | `row(id).getValList()`、`getObjList()`、`getVal(field)` | 读取指定行 |
| 行 | `row(id).setValue(value, field?, displayValue?)` | 设置单元格值，仅支持 PC 编辑表格 |
| 行 | `row(id).setStyle(style)`、`setReadOnly(readonly?, field?)` | 设置行样式或单元格只读 |
| 列 | `cell(field).getModel()`、`setStyle(style, rowId?)` | 读取列模型或设置列/单元格样式 |
| 列 | `cell(field).setHidden()`、`setRequired()` | 隐藏列或设置整列必填，必须遵守限定的加载事件 |
| 表 | `getData()`、`getDataExtends()`、`getModel()` | 读取数据、扩展数据和 BO 描述 |
| 表 | `isExist()`、`isVisible()`、`setHidden(value)`、`locate()` | 判断或控制表格状态 |
| 表 | `refresh(callback?)`、`gotoPage(page, callback?)` | 刷新或跳页 |
| 表 | `validate()` | 校验子表，返回 Promise；仅支持 PC 编辑表格 |
| 表 | `getInstance()`、`getButtons()` | 读取表格实例或工具条按钮；仅支持 PC 编辑表格 |
| 表 | `addData(callback?, checkSave?)`、`saveData(options?)` | 新增或保存；仅支持 PC 编辑表格 |
| 表 | `removeData(options?)`、`getSelectedData(isAll?)` | 删除或读取选中行；后者仅支持 PC 编辑表格 |

PC 限制、WBS 甘特图限制以及“只能在表格加载前/后事件调用”的方法是 API 契约的一部分。Agent 不得将 PC 编辑表格示例直接复用到移动端、普通表格或 WBS 以外的表格。

常用子表事件包括 `tableBeforeLoad`、`beforeLoadData`、`tableAfterLoad`、`createDataBefore`、`openRowData`、`openRowDataAfter`、`editActived`、`editClosed`、`saveDataBefore`、`saveDataAfter`、`removeDataBefore`、`removeDataAfter`、`insertDataBefore` 和 `insertDataAfter`。名称带 `Before` 的事件并非都能阻止动作，应以官方事件表的返回值列为准。

### 2.3 父表：`formApi.parent(layerOrTableName)`

只用于字段子表或子表表单打开场景。参数可传数字层级（`1` 为上一级）或父表表名，返回：

```ts
{ formApi: any; formController: any }
```

示例：

```js
const parentApi = formApi.parent(1).formApi;
const parentData = parentApi.data.getFormData().data;
```

### 2.4 消息：`formApi.feedback`

| 方法 | 用途 |
|---|---|
| `msg(message, type?, extendParams?)` | 通用消息，类型支持 `success`、`warning`、`info`、`error` |
| `ok()`、`error()`、`info()`、`warning()` | 对应消息类型的简写 |
| `dialog(options | "close")` | 打开或关闭对话框 |
| `drawer(options | "close")` | 打开或关闭侧边栏 |
| `msgBox(options)` | 确认/取消交互 |
| `bannerMsg(list)` | 显示一个或多个横幅消息 |

`dialog`、`drawer` 和 `bannerMsg` 可接收 HTML 或渲染函数。不得把用户输入或外部返回值未经转义直接拼入 HTML，避免 XSS。

### 2.5 流程与任务

| 入口 | 方法 | 用途 |
|---|---|---|
| `formApi.process` | `getInfo()` | 读取流程实例 ID、模型 ID、标题、状态、创建人、业务主键、父流程等信息 |
| `formApi.process` | `getHistoryOpinion()` | 读取历史审批意见数组 |
| `formApi.task` | `getInfo()` | 读取任务实例、当前节点、办理人、状态、优先级等信息 |
| `formApi.task` | `activityDefInfo()` | 读取当前节点定义的 `id`、`name`、`no` |
| `formApi.task` | `getCommentDefInfo()` | 读取审核菜单定义；仅支持表单加载时 |
| `formApi.task` | `getComment()` / `setComment(...)` | 读取或选择审核菜单；调用时机受表单加载场景限制 |

流程和任务状态值是业务判断依据，不要用页面文字或 DOM 状态代替。客户端改变审核菜单、只读或隐藏状态只影响交互层，服务端仍必须校验权限和业务规则。

### 2.6 表单工具与请求：`formApi.api` / `formApi.behavior`

| 入口 | 方法 | 返回/用途 |
|---|---|---|
| `formApi.api` | `awsuiaxios.post({ url, data?, alert? })` | `Promise`，调用平台请求接口 |
| `formApi.api` | `checkModifyState()` | `boolean`，判断表单是否修改 |
| `formApi.api` | `validate()` | `Promise`，校验整个表单 |
| `formApi.api` | `saveData({ showMsg?, isTransact?, isValidate?, callBack? })` | 保存表单 |
| `formApi.api` | `refreshPage()` / `reloadPage()` | 重新取数并渲染 / 浏览器整体重载 |
| `formApi.api` | `changeForm(id)` | 在多表单场景切换表单 |
| `formApi.api` | `loadJS()` / `loadCSS()` | 加载公共 JS/CSS |
| `formApi.api` | `new clsManager(id).set(cssText)` / `.remove()` | 动态维护样式表 |
| `formApi.api` | `executeAtScript(script)` | 解析 AT 公式 |
| `formApi.api` | `getSid()` / `getDeviceInfo()` | 读取 Session 或设备环境 |
| `formApi.behavior` | `openUrl(options)` | 以侧栏、对话框、新窗口、内嵌或页签打开 URL |

请求示例：

```js
try {
  const sid = await formApi.api.getSid();
  const result = await formApi.api.awsuiaxios.post({
    url: "jd",
    data: { sid, cmd: "com.example.order.query", orderId },
    alert: false
  });
  if (!result.data?.isOk) {
    formApi.feedback.error(result.data?.msg || "请求失败");
    return false;
  }
} catch (error) {
  formApi.feedback.error("网络或服务异常");
  return false;
}
```

`loadJS`、`loadCSS` 和 `openUrl` 只允许加载可信地址；URL 不应直接取自用户输入。

Form 的方法总览把 `executeAtScript()` 返回值写为 `string`，但同一官方章节的表单加载示例使用了 `await`。`await` 对同步值同样安全，因此需要兼容这类版本差异时优先写：

```js
const uid = await formApi.api.executeAtScript("@uid");
```

### 2.7 表单生命周期红线

| 事件 | 关键行为 |
|---|---|
| `formOnload` | 官方要求延迟后再调用 API |
| `beforeFormSave` | 返回 `false` 可阻止保存；可用 `eventContext.isTransact` 区分提交和保存 |
| `afterFormSave` | 保存完成后触发，不适合再阻止保存 |
| `beforeFormOnload` | 返回 `false` 阻止加载时，必须先执行 `eventContext.returnFalseMustExecThisFunction()` |
| `beforeFormChange` | 仅流程绑定多表单时有效；返回 `false` 可阻止切换 |

## 3. DW API

### 3.1 表格与数据

| 入口 | 常用方法 | 用途 |
|---|---|---|
| `DWApi.grid("表名")` | `row(id?).getValList()` / `getObjList()` | 读取行数据 |
| `DWApi.grid("表名")` | `setRowStyle()` / `setCellStyle()` | 设置行或单元格样式 |
| `DWApi.grid("表名")` | `getData()` | 读取当前表格数据 |
| `DWApi.grid("表名")` | `refreshGridData()` / `refreshGridView()` | 刷新数据或表格视图 |
| `DWApi.grid("表名")` | `getCheckedData(isAll?)` | 读取当前页或所有页选中数据 |
| `DWApi.grid("表名")` | `gotoPage()` / `pageInfo()` | 跳页或读取分页信息 |
| `DWApi.grid("表名")` | `getInstance()` / `getButtons()` | 读取实例或工具条按钮 |
| `DWApi.grid("表名")` | `setButtonHideByButton(button, hide?)` | 隐藏或显示指定按钮 |
| `DWApi.data` | `addData()` | 按视图配置新增数据 |
| `DWApi.data` | `removeData(field?, ids?, bindIds?, callback?, errorCallBack?)` | 删除视图数据 |
| `DWApi.data` | `refreshData(callback?)` | 刷新数据 |

`removeData` 是数据变更操作；必须从受控选择结果取得 ID，并让服务端重新校验权限。不要把任意 URL 参数直接组成删除 ID 数组。

### 3.2 页面行为：`DWApi.behavior`

| 方法 | 用途 |
|---|---|
| `closeCurrentOpenPage(name?, openType?)` | 关闭当前或指定的 `tab`、`dialog`、`inner`、`side` 页面 |
| `changeView(dwViewId)` | 切换到 `DWApi.view.model.viewTabs` 中指定的视图 |
| `openForm(config)` | 以 `side`、`dialog`、`blankwin`、`inner` 或 `tab` 打开表单 |
| `openUrl(config)` | 以上述展示方式打开 URL |

嵌套页面中官方也给出 `parent.DWApi.behavior`。使用前确认当前页面确实由数据视图打开；跨域 iframe 不能假设可访问父窗口。`openForm` 的 `rowData` 必须包含有效 `BINDID`，`openType` 常见值为 `open`、`readOnly`、`modify`。

### 3.3 其他模块

- `DWApi.feedback`：提供 `msg`、`ok`、`error`、`info`、`warning`、`dialog`、`drawer`、`msgBox`。
- `DWApi.tree.refresh(callback?, isAutoExpand?)`：仅导航树视图有效；`isAutoExpand` 默认 `true`，表示记忆展开状态。
- `DWApi.api` / `DWApi.tools`：提供 `awsuiaxios`、`loadJS`、`loadCSS`、`clsManager`、`executeAtScript`、`getSid` 和 `getDeviceInfo`。

## 4. Portal API

| 入口 | 方法 | 用途 |
|---|---|---|
| `portalApi.ui(componentId)` | `getObj()` | 取得组件模型、层级路径、布局和运行参数 |
| `portalApi.ui(componentId)` | `isExist()` / `locate()` | 判断组件存在或滚动定位 |
| `portalApi.feedback` | `msg`、消息简写、`dialog`、`drawer`、`msgBox`、`bannerMsg` | 门户消息和交互容器 |
| `portalApi.behavior` | `openPortalPage(id, url?)` | 只传已有子门户 ID 时切换页签；传唯一 ID 和 URL 时打开新页面 |
| `portalApi.behavior` | `closeCurrentPage()` | 关闭当前页并回到门户主界面 |
| `portalApi.api` | `awsuiaxios.post()`、刷新、资源加载、公式、Session、设备信息 | 请求与通用工具 |

组件不存在时，除 `isExist()` 外的调用可能报错。门户组件脚本不得假定自己运行在表单或视图内部。

## 5. DataV API

数据大屏目前分为两个模块：

- `window.DataVApi.feedback`：`msg`、`ok`、`error`、`info`、`warning`、`dialog`、`drawer`、`msgBox`。
- `window.DataVApi.api`：`awsuiaxios.post()`、`loadJS()`、`loadCSS()`、`executeAtScript()`、`getSid()`、`getDeviceInfo()`。

官方方法页将 DataV 的 `executeAtScript()` 标为 `Promise<string>`，应使用 `await`。其他场景的总览或方法页对 AT 公式返回值描述并不完全一致；跨版本最稳妥的方式是按当前场景文档编写，并在目标平台实测返回类型。

## 6. Session、异步与安全

页面 Session 可通过各场景的 `api.getSid()` 获取。表单页还可见：

```js
$this.AWSPageContext.settingParam.sessionId;
window.formApi.context.instance.AWSPageContext.settingParam.sessionId;
```

表单只读状态：

```js
const readonly = formApi.context.formController.get().value.security.readonly;
```

必须遵守以下边界：

1. Session 只用于当前平台请求上下文。表单调用 `jd` 时，建议每次请求前通过 `await formApi.api.getSid()` 动态取值，并将 `sid` 与 `cmd` 一起放入 `data`；不写入日志、业务表、URL、前端持久化或错误提示，也不硬编码。
2. 前端隐藏、只读、必填和按钮隐藏只提供交互约束，不能代替后端鉴权、字段校验或数据权限。
3. `validate()`、网络请求以及方法页明确标为 Promise 的接口必须 `await` 或返回 Promise；失败分支要终止后续保存/提交。
4. 回调式保存、删除和刷新接口不应被臆断为同步完成；依赖结果的逻辑放入回调或经目标版本验证后的 Promise 链。
5. `reloadPage()` 会丢失未保存状态；先检查 `checkModifyState()`，再决定是否提示用户。
6. 对话框 HTML、动态脚本、动态样式和目标 URL 必须来自可信来源。

## 7. Agent 实现检查清单

- 已确定运行场景，并使用正确的根对象。
- 异步回调中没有依赖不稳定的 `this`。
- 字段、表格或门户组件调用前已判断是否存在。
- 已核对 PC、移动端、编辑表格、普通表格、WBS 和导航树等适用限制。
- before 事件只有在官方声明允许时才用 `false` 阻止动作。
- 网络请求、校验和公式解析已按当前方法签名处理成功与失败。
- Session 没有泄露，后端接口仍重新鉴权。
- 客户端显隐和只读没有被当作安全控制。
- 复杂参数、返回结构和版本差异已回到对应官方页面复核。

## 官方依据

- [前端 JS API 总览](https://docs.awspaas.com/7#/article/1671413601453518850?bookId=821116598361534464)
- [表单 Form API](https://docs.awspaas.com/7#/article/1671413685591257089?bookId=821116598361534464)：[主表](https://docs.awspaas.com/7#/article/1656485974456446978?bookId=821116598361534464)、[子表](https://docs.awspaas.com/7#/article/1656486007130075137?bookId=821116598361534464)、[父表](https://docs.awspaas.com/7#/article/1656486042999762946?bookId=821116598361534464)、[消息](https://docs.awspaas.com/7#/article/1656486079725088770?bookId=821116598361534464)、[流程](https://docs.awspaas.com/7#/article/1656486108099555329?bookId=821116598361534464)、[任务](https://docs.awspaas.com/7#/article/1656486134427201537?bookId=821116598361534464)、[其他 API](https://docs.awspaas.com/7#/article/1656486153473536001?bookId=821116598361534464)、[场景示例](https://docs.awspaas.com/7#/article/1662024042840109058?bookId=821116598361534464)
- [视图 DW API](https://docs.awspaas.com/7#/article/1671413815392382978?bookId=821116598361534464)：[表格](https://docs.awspaas.com/7#/article/1656538806761074689?bookId=821116598361534464)、[数据](https://docs.awspaas.com/7#/article/1656538859139543042?bookId=821116598361534464)、[行为](https://docs.awspaas.com/7#/article/1656538889044930562?bookId=821116598361534464)、[消息](https://docs.awspaas.com/7#/article/1656538928521719809?bookId=821116598361534464)、[导航树](https://docs.awspaas.com/7#/article/2019233714552471553?bookId=821116598361534464)、[其他 API](https://docs.awspaas.com/7#/article/1656538962139066369?bookId=821116598361534464)、[场景示例](https://docs.awspaas.com/7#/article/1656539069928484866?bookId=821116598361534464)
- [门户 Portal API](https://docs.awspaas.com/7#/article/1999055193398091778?bookId=821116598361534464)：[组件](https://docs.awspaas.com/7#/article/1999295011411501058?bookId=821116598361534464)、[消息](https://docs.awspaas.com/7#/article/1999295162712629249?bookId=821116598361534464)、[行为](https://docs.awspaas.com/7#/article/2086697012860030978?bookId=821116598361534464)、[其他 API](https://docs.awspaas.com/7#/article/1999295224373092354?bookId=821116598361534464)、[门户页面水印](https://docs.awspaas.com/7#/article/2003038037757689857?bookId=821116598361534464)
- [数据大屏 DataV API](https://docs.awspaas.com/7#/article/2056672004817584130?bookId=821116598361534464)：[消息](https://docs.awspaas.com/7#/article/2057407194842038273?bookId=821116598361534464)、[其他 API](https://docs.awspaas.com/7#/article/2057407366544261121?bookId=821116598361534464)
- [常用参数获取](https://docs.awspaas.com/7#/article/1666981256847732738?bookId=821116598361534464)

资料核对日期：2026-09-02。官方前端 JS API 总览当前更新日期为 2026-05-21；升级平台后应重新核对方法签名和运行上下文。

## 2026-12-10本机7表单事件运行补充

字段/子表原生事件、精确上下文和MCP参数已在[7事件与权限专题](../../mcp/7平台表单事件与权限建模.md)整理。实测PC AjaxTable的removeData API不经过工具条removeDataBefore/After；删除后事件的缓存可能仍含已删行；顶层草稿保存不保证触发子表saveDataBefore，独立grid.saveData可触发；原生保存回调也可能在保存前拒绝时调用。关键业务校验放表单beforeFormSave并catch异步失败后return false，后端继续重验。不能根据方法名推断调用完成或持久化成功。


## 数据窗口全局脚本的独立注入（7.1GA 试点）

如多个数据窗口都需要加载同一组 JS，不建议复制到每个视图的用户扩展脚本。可使用独立应用监听 `CLIENT_DW_PORTAL`，在原生页面返回的 `</head>` 前补充启动脚本，再调用 `window.DWApi.api.loadJS(url, callback)`。脚本地址从应用参数 `DW_GLOBAL_JS_URLS` 读取，多个地址按换行、逗号或分号分隔。实现样例见 [`通用脚手架/aws7/com.awspaas.user.apps.dwglobalassets`](../../通用脚手架/aws7/com.awspaas.user.apps.dwglobalassets/README.md)。

该方案只改写页面 HTML，不修改数据窗口模型、SQL 或数据接口；必须限制为受信任的静态地址，并在目标环境验证 CSP、跨域策略和页面运行时是否已创建 `window.DWApi`。本轮已编译打包，尚未安装到服务做浏览器实测。

### 6.4GA 数据窗口全局资源

见 [6.4 工程与测试](../../通用脚手架/aws64/README.md)。[加载器](../../通用脚手架/aws64/web/com.awspaas.user.apps.dwglobalassets/js/loader.js)在 DOM 就绪时逐项检查 `DWApi.api.loadCSS` 与 `loadJS`，缺少对应方法时使用原生 link 或 script。奇偶行颜色由独立 CSS 控制，JS 可留空。本机 6.4GA PC 实测仅配 CSS 时前两行仍交替显示浅蓝和浅橙，恢复 JS 并重启应用后，两项均生效。
