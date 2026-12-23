# 表单、文件与字典 API

本文整理 `FormAPI`、BO 附件 API、`DCAPI` 和 `DictAPI` 的服务端选型。它们分别负责表单页面/链接、BO 附件字段、底层文件存储和基础字典；普通 BO 业务记录的增删改查见 [SDK与API索引](SDK与API索引.md)。

> **6.3GA 提示**：6.3 的 `FormAPI` **没有**下文列出的 `getCDSValue`（3 个重载）、
> `setCDSValue`（2 个重载）、`getHwsignatgureData`、`copyHWSignatureData`。
> 依赖这些方法的代码在 6.3 编译不过，需改用其他存储或放弃该能力。
> 6.3 有 33 个 `FormAPI` 方法、7.1 有 39 个，其余方法两版一致，见 [6.3GA开发差异.md](../../../63ga/03-扩展开发/6.3GA开发差异.md) §4。

## 1. 入口

```java
FormAPI formAPI = SDK.getFormAPI();
DCAPI dcAPI = SDK.getDCAPI();
DictAPI dictAPI = SDK.getDictAPI();
```

| API | 主要职责 |
|---|---|
| `FormAPI` | 生成表单页面和 URL、工具栏按钮、审批记录、表单跟踪、自定义数据源、手写签批和快照 |
| `BOAPI` 附件方法 | 查询 BO 附件元数据、读取/上传/更新/删除/复制附件、取得附件的 DC 上下文 |
| `DCAPI` | 按 `DCContext` 读写或复制文件、查询 DC Profile、字节加解密 |
| `DictAPI` | 按应用和字典 key 查询字典显示值或全部选项 |

## 2. FormAPI

### 表单页面和 URL

| 方法 | 用途 |
|---|---|
| `getFormPage(...)` | 返回表单页面 HTML，可指定实例、任务、打开状态、页码、表单、BOID、语言和工具栏 |
| `getFormURL(...)` | 返回表单页面 URL |
| `getDWFormMainPage/getDWFormURL` | 返回 DW 仅存储实例表单或 URL |
| `getFormTokenUrl(taskInstId)` | 生成包含 Token 的无会话表单 URL，默认有效期 3 天 |
| `getFormTrackURL(...)` | 生成流程跟踪 URL |

`getFormMainPage` 和 `getFormMainURL` 在 V7.2.1 已标记过时，分别改用 `getFormPage` 和 `getFormURL`。新代码不要继续引用过时方法。

`openState`、`currentPage`、`formDefId` 和 `boId` 必须来自当前任务、模型和业务数据的可信上下文。不能允许浏览器任意指定这些 ID 后由服务端直接生成可访问页面。

### 按钮、审批与附属数据

| 方法 | 用途 |
|---|---|
| `getFormSysButtonsJSON(...)` | 获取平台系统按钮 JSON |
| `getFormExtendsButtonsJSON(...)` | 获取节点扩展按钮 JSON |
| `getFormHistoryOpinionJSON/HTML(...)` | 获取流程审批记录 JSON 或平台 HTML 片段 |
| `getCDSValue/setCDSValue(...)` | 读取或设置持久化自定义数据源值 |
| `getHwsignatgureData(...)` | 取得手写签批字段数据；方法名按 JavaDoc 原拼写使用 |
| `copyHWSignatureData(...)` | 复制签批字段文件 |
| `getLastSnapshotPDFFile(...)` | 取得最新表单快照 PDF 文件 |

自定义数据源必须在设计器中开启“持久化”后，`getCDSValue/setCDSValue` 才适用。审批 HTML 来自平台，但输出到其他页面时仍应遵守目标页面的 CSP 和输出安全规则。

`getFormHistoryOpinionJSON(userContext, processInstId)` 可取得审批记录 JSON，适合在打印、归档或受控集成中使用。返回结构属于表单 API 的展示契约，处理前要检查空值和 JSON 字段；不要通过截取 `UserName` 等展示 HTML/文本来推导稳定 UID。业务需要准确的任务、办理人和历史状态时，优先使用 `HistoryTaskQueryAPI` 或平台明确提供的结构化字段，并处理退回、并行、多实例、代理及同一节点多次办理。

### Token URL 风险

`getFormTokenUrl(taskInstId)` 生成的 URL 不需要用户 SID 即可访问任务页面，实质上是有有效期的访问凭证：

- 只发给经过授权的目标用户；
- 不写普通日志、监控标签或公开消息；
- 不在第三方跳转 URL 中继续透传；
- 泄露后按平台能力撤销或使相关访问失效；
- 后端敏感操作仍应执行服务端权限和业务状态校验。

## 3. BOAPI：表单附件字段

本机 6.3.GA.0808 的实际类型是 `com.actionsoft.bpms.commons.formfile.model.delegate.FormFile`。主表和子表都按各自记录 ID 调用 `getFiles`。PC 上传 20 字节文件时元数据为 32，SDK 读流与浏览器下载均为 20，需单独计算实际长度和摘要。见[主子表附件核验](../../../63ga/mcp/6.3GA主子表附件建模与核验.md)。

BO 表的“表单附件”字段优先使用 `SDK.getBOAPI()`。附件由两部分组成：`FormFile`/`FormFileModel` 保存文件 ID、文件名、大小和业务关联等元数据，文件内容通过 `InputStream` 读写。不要把附件字段当作普通字符串字段，也不要直接修改附件字段值来代替附件 API。

### 3.1 方法速查

| 方法 | 用途 | 关键语义 |
|---|---|---|
| `getFiles(boId, fieldName)` | 查询某条 BO 记录指定附件字段的全部文件 | `fieldName` 必须是表单附件类型；无文件返回 `null`，不是空列表 |
| `getFile(fileId)` | 按附件文件 ID 读取内容 | 文件不存在返回 `null`；调用方负责关闭 `InputStream` |
| `getFile(fileId, repositoryName)` | 从指定仓库读取内容 | 官方文档说明该重载场景的 `repositoryName` 使用 `DCConst.REPOSITORY_UI_FILE` |
| `upFile(formFile, data)` | 上传新附件，或更新已有附件及元数据 | `formFile.id` 非空时为更新；`data == null` 时只更新备注等附属信息；调用方管理输入流 |
| `upFile(formFile, repositoryName, data)` | 在指定仓库上传或更新附件 | 仅在明确知道字段仓库配置时使用 |
| `removeFile(fileId)` | 删除一个附件 | `fileId` 来自 `FormFile.getId()`；是真实删除操作 |
| `removeFiles(boId, fieldName)` | 删除某个附件字段的全部文件 | 影响整字段，调用前必须再次核对 BOID 和字段名 |
| `getFileDCContext(...)` | 根据 `FormFile` 取得底层 `DCContext` | 支持仓库名和 `UserContext` 重载；需要底层 DC 能力时使用 |
| `copyFileTo(...)` | 把源 BO 附件字段的全部文件复制到目标字段 | 目标任务 ID 与任务无关时可为空；提供保留创建人及跨仓库重载 |

`fileId`、`boId`、`processInstId` 和 `taskInstId` 是四种不同的标识。先通过 `getFiles(boId, fieldName)` 得到 `FormFile`，再用 `FormFile.getId()` 读取或删除具体文件。

### 3.2 FormFileModel 元数据

`com.actionsoft.bpms.commons.formfile.model.FormFileModel` 是 `FormFile` 的通用实现类，可通过 `new FormFileModel()` 构造后传给 `upFile`。高频字段如下：

| 属性方法 | 含义 |
|---|---|
| `get/setId` | 附件文件 ID；上传时非空会进入已有附件更新逻辑 |
| `get/setAppId` | 文件在文档中心所属的应用 ID |
| `get/setProcessInstId`、`get/setTaskInstId` | 流程和任务实例关联；DW 仅存储场景的任务 ID 允许为空 |
| `get/setBoId`、`get/setBoName`、`get/setBoItemName` | BO 记录 ID、BO 表名、附件字段名 |
| `get/setFileName`、`get/setFileSize` | 文件名和字节大小 |
| `get/setCreateUser`、`get/setCreateDate` | 上传人账号和上传时间 |
| `get/setRemark`、`get/setOrderIndex` | 备注和排序序号 |
| `get/setSecurityLevel` | 密级；默认 `SecurityLevelConst.LAYER_0`（普通） |
| `get/setGroupName`、`get/setExt1` | 分组和扩展信息；只有明确使用对应平台机制时才赋值 |

### 3.3 查询并读取附件

```java
import java.io.InputStream;
import java.util.List;

import com.actionsoft.sdk.local.SDK;

// FormFile 是 BOAPI.getFiles(...) 返回的平台附件类型；
// 其实际包名以目标项目依赖为准，不要根据 FormFileModel 的包名猜测。
List<FormFile> files = SDK.getBOAPI().getFiles(boId, "ATTACHMENT_FIELD");
if (files != null) {
    for (FormFile file : files) {
        try (InputStream input = SDK.getBOAPI().getFile(file.getId())) {
            if (input == null) {
                continue; // 元数据存在，但文件内容未找到。
            }
            // 流式消费 input；不要无上限地读入 byte[]。
        }
    }
}
```

V7.2.1 JavaDoc 的公开类总表列出 `FormFileModel`，但没有单独列出 `FormFile`，因此本文不虚构 `FormFile` 的 import。开发时让 IDE 从目标平台依赖解析 `BOAPI.getFiles` 的实际返回类型；不要擅自把方法签名改成 `List<FormFileModel>`。

读取前应校验当前用户能否访问对应 BO 记录和字段，不能因为知道 `fileId` 就直接向外提供下载。文件名只用于展示或下载响应；写入磁盘时必须进行路径和文件名安全处理。

### 3.4 上传新附件

```java
import java.io.InputStream;

import com.actionsoft.bpms.commons.formfile.model.FormFileModel;
import com.actionsoft.sdk.local.SDK;

FormFileModel file = new FormFileModel();
file.setAppId(appId);
file.setProcessInstId(processInstId);
file.setTaskInstId(taskInstId); // DW 仅存储且与任务无关时允许为空。
file.setBoId(boId);
file.setBoName(boName);
file.setBoItemName("ATTACHMENT_FIELD");
file.setCreateUser(uid);
file.setFileName(originalFileName);
file.setFileSize(fileSize);

try (InputStream input = openTrustedInputStream()) {
    SDK.getBOAPI().upFile(file, input);
}
```

示例中的 ID、字段名和元数据必须来自已校验的业务上下文。上传前还应限制文件大小、扩展名和实际内容类型，规范化文件名，并按业务要求执行病毒/恶意内容检测。不要接受浏览器传来的 `boId`、`processInstId`、`taskInstId` 后未经关系校验就写入。

更新已有附件时设置已存在的 `file.id`；传入新流会更新附件内容及信息，传入 `null` 只更新备注等附属信息。若只更新元数据，应先通过 `getFiles` 取得原 `FormFile`，避免自己拼造不完整的关联信息。

“图片标识”组件是特殊上传场景：可在 `FormFileModel.ext1` 中放置裁切参数 JSON，平台会按图片标识机制处理，并使用 `createUser` 构造用户上下文；不要对普通附件字段写入这类扩展值。该机制在官方 JavaDoc 中标注为 6.2.14 之后支持。

| `ext1` 属性 | 含义 |
|---|---|
| `x`、`y` | 原图裁切区域的起点坐标，单位 px |
| `width`、`height` | 原图裁切区域的宽高，单位 px |
| `showWidth`、`showHeight` | 输出显示区域宽高；当前图片标识机制按正方形使用 |
| `ratio` | 缩放比例，`1` 为原尺寸，`0.5` 为缩小 50% |

把已有附件图片写入图片标识字段时，仍然走标准 BO 附件读取和上传链路：

```java
List<FormFile> sourceFiles = SDK.getBOAPI()
    .getFiles(boId, sourceAttachmentField);
if (sourceFiles == null || sourceFiles.isEmpty()) {
    return;
}

FormFile source = sourceFiles.get(0); // 业务明确只取第一张时才这样做。
FormFileModel target = new FormFileModel();
target.setAppId(appId);
target.setBoId(boId);
target.setBoName(boName);
target.setBoItemName(imageField);
target.setProcessInstId(processInstId);
target.setTaskInstId(taskInstId);
target.setCreateUser(userContext.getUID());
target.setFileName(source.getFileName());
target.setExt1(cropJson);

try (InputStream input = SDK.getBOAPI().getFile(source.getId())) {
    if (input == null) {
        throw new IllegalStateException("源附件内容不存在");
    }
    SDK.getBOAPI().upFile(target, input);
}
```

裁切坐标必须以实际图片尺寸为准，并校验所有数值非负、区域不越界、输出尺寸合理。上传前还要验证源附件确实是允许的图片格式，不能只信任扩展名。不要照搬固定坐标，也不要假定附件列表一定存在或只有一张。

### 3.5 复制、删除与 DC 上下文

`copyFileTo` 复制的是源附件字段中的**全部文件**。基本重载参数依次为：源 BOID、源字段、目标 BOID、目标 BO 名、目标字段、目标流程实例 ID、目标任务实例 ID；另有 `keepCreateUser` 以及源/目标仓库名重载。复制前同时校验源读取权限、目标写入权限和字段类型。

`removeFile` 和 `removeFiles` 不应通过“清空 BO 字段值”替代。删除前解析并记录准确的 BOID、字段名、文件 ID 和操作者；批量删除尤其要避免把流程实例 ID（`BINDID`）误传成 BOID。

只有需要操作仓库、底层处理器或文档中心能力时，才从 `getFileDCContext(formFile...)` 转入 `DCAPI`。一般 BO 附件上传下载继续使用 `BOAPI`，避免绕过 BO 附件元数据和关联维护。

## 4. DCAPI

| 方法 | 用途 | 资源要求 |
|---|---|---|
| `read(DCContext)` | 从 DC 读取文件并返回 `InputStream` | 调用方关闭流 |
| `write(InputStream, DCContext)` | 把流写入 DC | 调用方按 JavaDoc和存储实现管理输入流 |
| `copyDCFile(source, target)` | 在 DC 上下文之间复制文件 | 目标未设置文件名时沿用源文件名 |
| `getDCProfile(appId, repositoryName)` | 取得 DC 注册配置 | 未注册时处理空值或异常 |
| `encrypt/decrypt(byte[], password)` | 对字节数据进行对称加解密 | 密码不得硬编码或记录日志；大文件避免一次性读入内存 |

```java
try (InputStream input = SDK.getDCAPI().read(context)) {
    if (input == null) {
        throw new IllegalArgumentException("文件不存在");
    }
    // 流式处理文件
}
```

完整的 DC 仓库、上传下载、临时文件和第三方对象存储说明见 [DC文件处理器.md](DC文件处理器.md)。BO 附件字段优先使用 `BOAPI.getFiles/getFile/upFile`；已经取得明确 `DCContext` 或处理自定义仓库时使用 `DCAPI`。

## 5. DictAPI

### 查询单个显示值

```java
String label = SDK.getDictAPI().getValue(
    appId,
    dictKey,
    itemNo
);
```

重载形式：

| 方法 | 用途 |
|---|---|
| `getValue(appId, dictKey, itemNo)` | 以默认代码字段匹配并返回默认名称 |
| `getValue(appId, dictKey, itemNo, valueFieldName)` | 指定返回字段 |
| `getValue(appId, dictKey, keyValue, keyFieldName, valueFieldName)` | 同时指定匹配字段和返回字段 |

### 查询全部选项

```java
JSONArray items = SDK.getDictAPI().queryValue(appId, dictKey);
```

[6.3GA 实测](../../05-实施交付/已运行流程的变更.md#税率下拉能选但保存失败)中 `queryValue` 返回的数组元素是 `HashMap`，请按 `Map<?,?>` 取标准键，避免逐项强转 `JSONObject`。`ISACTIVE` 的布尔真与数值 `1` 都要识别。

`queryValues(appId, dictKey)` 已过时，应使用 `queryValue(...)`。

`DictAPI` 暴露的标准字段常量包括：

- `FIELD_NO`：代码；`FIELD_PNO`：上级代码；
- `FIELD_CNNAME/FIELD_ENNAME/FIELD_BIG5NAME`：多语言名称；
- `FIELD_ISACTIVE/FIELD_ISLEAF`：有效状态和叶子标志；
- `FIELD_EXTTEXT*`、`FIELD_EXTINT*`、`FIELD_EXTDOUBLE*`、`FIELD_EXTDATE*`：扩展字段。

优先使用常量而不是硬编码标准字段名。字典展示值可能随语言和配置变化，业务持久化应保存稳定代码，不要把显示名称当作唯一业务键。

## 6. 选型

| 需求 | 入口 |
|---|---|
| 生成办理表单 HTML 或 URL | `FormAPI.getFormPage/getFormURL` |
| 生成免 SID 的任务表单链接 | `FormAPI.getFormTokenUrl`，按凭证处理 |
| 获取审批记录或按钮定义 | `FormAPI` 对应 JSON/HTML 方法 |
| 读写表单持久化自定义数据源 | `FormAPI.getCDSValue/setCDSValue` |
| 读取 BO 附件字段 | `BOAPI.getFiles/getFile` |
| 上传、更新或删除 BO 附件 | `BOAPI.upFile/removeFile/removeFiles` |
| 在两个 BO 附件字段间复制文件 | `BOAPI.copyFileTo` |
| 已有 DCContext、自定义仓库或复制底层文件 | `DCAPI` |
| 单个字典代码转显示值 | `DictAPI.getValue` |
| 获取字典全部选项 | `DictAPI.queryValue` |

## 7. Agent 检查清单

- 是否把 BO 数据操作误交给了 `FormAPI`？
- 是否把审批记录的展示文本误当成稳定的数据协议或用户标识？
- 是否使用了已过时的 `getFormMainPage/getFormMainURL/queryValues`？
- 表单、流程、任务和 BOID 是否属于同一业务上下文？
- Token URL 是否按敏感凭证保护？
- 所有输入输出流是否被正确关闭？
- 大文件是否采用流式处理，避免整文件进入 JVM 堆？
- 是否先验证了 `fileId` 对应的 BO 记录、字段和当前用户权限？
- 上传附件的 BOID、BINDID、任务 ID 和字段名是否属于同一业务上下文？
- 是否把 `getFiles` 的无文件结果按 `null` 处理，而非假设为空列表？
- 删除单文件和清空整个附件字段是否选择了正确的方法并保留审计信息？
- 字典业务值是否保存代码而非显示名称？

## 8. 参考

- [FormAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/FormAPI.html)
- [BOAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/BOAPI.html)
- [FormFileModel JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/commons/formfile/model/FormFileModel.html)
- [DCAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/DCAPI.html)
- [DictAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/DictAPI.html)
- [DC文件处理器.md](DC文件处理器.md)
- [图片标识用代码上传示例](https://docs.awspaas.com/7#/article/1972843565740748802?bookId=1068976075155189760)
