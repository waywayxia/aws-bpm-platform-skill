# 表单子表与 Excel 扩展

本专题记录表单 Ajax 子表的服务端行过滤与展示控制，以及平台表单 Excel 导入、导出过程中的工作簿转换。这些能力运行在表单引擎后端，不是浏览器端 `formApi`。

## 1. 子表行过滤与展示

实现 `FormGridFilterListener`：

```java
public final class ExampleGridFilter extends FormGridFilterListener {

    @Override
    public FormGridRowLookAndFeel acceptRowData(
            ProcessExecutionContext ctx,
            List<BOItemModel> fields,
            BO row) {

        FormGridRowLookAndFeel look = new FormGridRowLookAndFeel();
        if (!canReadRow(ctx.getUserContext(), row)) {
            look.setDisplay(false);
        }
        return look;
    }

    @Override
    public String getCustomeTableHeaderHtml(
            ProcessExecutionContext ctx,
            FormItemModel formItem,
            List<String> displayPolicy) {
        return null;
    }

    @Override
    public String orderByStatement(ProcessExecutionContext ctx) {
        return null;
    }
}
```

当前项目确认的三个核心回调：

| 回调 | 用途 |
|---|---|
| `acceptRowData(...)` | 对每条 BO 子表记录设置是否显示，并可结合字段模型调整展示 |
| `getCustomeTableHeaderHtml(...)` | 自定义表头 HTML；方法名中的 `Custome` 是平台实际拼写 |
| `orderByStatement(...)` | 返回子表排序片段 |

当前 BO 名可从上下文取得：

```java
String boName = ctx.getParameterOfString(
    ListenerConst.FORM_EVENT_PARAM_BONAME);
```

实现边界：

- `acceptRowData` 是逐行回调，禁止每行分别访问数据库或外部系统。
- 行隐藏可以改善展示，但不能代替服务端数据权限；其他 API 仍可能直接读取 BO。
- `orderByStatement` 只能返回代码内确定的字段和方向，不得拼接请求参数。
- 自定义表头 HTML 必须转义动态内容，避免 XSS。
- 修改传入的字段模型列表可能影响当前表格后续渲染；只做当前场景必需的调整。

## 2. Excel 工作簿转换

继承 `ExcelTransformListener` 并实现 `fixExcel`：

```java
public final class ExampleExcelTransform extends ExcelTransformListener {

    @Override
    public Workbook fixExcel(ProcessExecutionContext ctx, Workbook workbook) {
        String phase = ctx.getParameterOfString(
            ListenerConst.FORM_EVENT_PARAM_EXCEL_TIMESTATE);

        if (ListenerConst.FORM_EXCEL_TIMESTATE_IMPORT_BEFORE.equals(phase)) {
            validateWorkbook(workbook);
        } else if (ListenerConst.FORM_EXCEL_TIMESTATE_IMPORT_AFTER.equals(phase)) {
            normalizeImportedRows(ctx);
        } else if (ListenerConst.FORM_EXCEL_TIMESTATE_EXPORT_AFTER.equals(phase)) {
            decorateExport(workbook);
        }
        return workbook;
    }
}
```

实际项目中出现的阶段常量：

| 常量 | 含义 |
|---|---|
| `FORM_EXCEL_TIMESTATE_IMPORT_BEFORE` | 导入前，可校验或预处理工作簿 |
| `FORM_EXCEL_TIMESTATE_IMPORT_AFTER` | 导入后，可规范化已经写入的业务数据 |
| `FORM_EXCEL_TIMESTATE_EXPORT_AFTER` | 导出数据生成后，可调整工作簿 |
| `FORM_EXCEL_TIMESTATE_DOWNLOADTPL_BEFOR` | 下载导入模板前；常量中的 `BEFOR` 是当前平台实际拼写 |

`Workbook` 为 Apache POI 对象。实现不得假定只有一种工作簿实现，也不能无条件把它强转成 `HSSFWorkbook` 或 `XSSFWorkbook`。

## 3. 导入阶段的副作用

不要在 `IMPORT_BEFORE` 中先删除现有子表数据再等待导入结果。工作簿校验或后续写入一旦失败，旧数据已经丢失。

更安全的做法：

1. 导入前只校验文件结构、表头、必填列、数据类型和最大行数。
2. 导入到临时区或带批次号的数据中。
3. 全部校验通过后，在一个明确事务中替换正式数据。
4. 记录批次、操作者、来源文件和错误行。

如果平台固定导入流程无法实现临时区，至少先备份原数据并提供恢复路径。

## 4. 数据规范化

导入后常见操作包括字典值转换、数字精度处理、生成业务编码和补齐派生字段。处理时注意：

- Excel 数字、日期和字符串单元格类型可能不同，读取前先判断类型。
- `BigDecimal` 应从字符串构造，明确精度和舍入方式。
- 字典查询应批量加载成 Map，避免每行每字段查库。
- 业务编码生成使用平台规则或可靠序列，不能用当前最大值加一。
- 修改 BO 后使用 BO API 更新，并记录失败行；不要拼接 SQL 写入用户输入。

## 5. 内存与文件安全

- 在处理前限制文件大小、Sheet 数、行数和列数，防止压缩炸弹和内存耗尽。
- 不信任文件名、公式、超链接和外部引用。
- 大数据量导出优先使用平台支持的流式工作簿；是否可用以目标版本为准。
- 不在日志中输出完整工作簿内容。
- 返回原 `Workbook` 或明确构造的新工作簿，并确保调用方仍负责最终输出与释放。

## 6. Agent 检查清单

- 当前逻辑运行在表单子表后端还是浏览器端？
- 行隐藏是否被误当成数据权限？
- 是否在逐行回调中产生 N+1 查询？
- Excel 阶段常量是否与操作时机匹配？
- 导入前的清理动作是否可回滚或恢复？
- 是否限制文件大小、行列数量并处理混合单元格类型？
- 动态 HTML、排序和 SQL 是否只使用可信内容？

## 关联

- 流程与表单事件：[事件监听器.md](./事件监听器.md)
- BO 操作：[SDK与API索引.md](./SDK与API索引.md)
- 文件处理：[表单文件与字典API.md](./表单文件与字典API.md)
- 前端组件：[../前端/表单组件运行时属性.md](../前端/表单组件运行时属性.md)

资料核对日期：2026-09-23。本文根据实际项目中的多种子表过滤器和 Excel 转换监听器归纳，绑定配置和完整阶段集合需按目标版本验证。
