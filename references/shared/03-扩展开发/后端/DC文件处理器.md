# DC 文件处理器

DC（Doc Center）为每个 App 存取和管理非结构化文件，按根目录命名规则决定存储深度和安全能力，并为 App 分配私有存储空间。

本文覆盖 DC 的核心模型、生命周期钩子、注册、上传下载、临时文件、接管流、匿名下载和第三方对象存储。

## 1. 适用场景

- 为 App 申请私有文件仓库。
- 在上传前改名、校验或写入业务关联信息。
- 上传成功后解析文件、建立索引或执行后续处理。
- 上传失败时补偿业务记录。
- 下载前执行权限校验。
- 由 Java 提供下载输入流，接管实际存储。
- 结合 AWS `cmd` 请求框架的 `upfile` 组件实现页面上传。

结构化业务数据仍应存入 BO；不要把 DC 当作任意数据库替代品。

## 2. 实现类

继承：

```java
com.actionsoft.bpms.server.fs.AbstFileProcessor
```

该抽象类已经提供默认空实现。只覆盖需要干预的事件，不需要为了注册而重写所有方法。

| 钩子 | 时机 | 返回 / 用途 |
|---|---|---|
| `uploadReady(param)` | 上传文件前 | 返回 `false` 阻止上传；可通过 `DCContext` 改文件名 |
| `uploadBeforeEncrypt(param)` | 原始文件已保存、加密前 | 仅需要加密时触发；可读取原文做索引等处理 |
| `uploadSuccess(param)` | 上传成功后 | 后续解析或成功回调 |
| `uploadError(param)` | 上传失败后 | 补偿 `uploadReady` 中的业务变更 |
| `downloadValidate(param)` | 下载前 | 返回 `false` 阻止下载；拒绝信息写入 `DCMessage` |
| `downloadContent(param)` | `repositoryName` 以 `!` 开头时 | 由 Java 返回下载 `InputStream` |
| `downloadComplete(param)` | 下载结束 | 清理临时资源或记录完成状态 |

事件参数 Map 中以 `DCContext` 为键取得当前 DC 上下文。具体键常量和上下文方法以当前版本 JavaDoc 为准。

## 3. 注册

使用 `DCPluginProfile`，在 App 唯一的 `PluginListener` 中注册：

```java
profiles.add(new DCPluginProfile(
    repositoryName,
    MyFileProcessor.class.getName(),
    "业务附件仓库",
    false));
```

| 参数 | 含义 |
|---|---|
| `repositoryName` | DC 根目录 / 文件仓库根目录名，区分大小写 |
| `clazz` | 处理器实现类完整路径 |
| `desc` | 仓库说明 |
| `isCommon` | 是否允许其他 App 访问 |

除非有明确跨 App 需求，`isCommon` 使用 `false`。全局 DC 名称不能与其他全局 DC 重名。

## 4. 根目录命名规则

建议只使用英文字母和数字，不使用中文、空格或特殊字符。

| 命名形式 | 语义 |
|---|---|
| 前缀 `-` | 标准 DC，平台自动加密 / 解密，对开发代码透明 |
| 前缀 `!` | 接管读写流；DC 不执行实际文件读写，名称代表虚拟目录 |
| 后缀 `-` | 四级存储：`%gDeep%/%groupValue%/%fDeep%/%fileValue%/` |

DC 根目录名进入生产使用后不允许修改，因此必须在建模阶段确定稳定名称和迁移方案。

若 `groupValue` 或 `fileValue` 可能达到数万个，使用后缀 `-` 的四级存储，避免超过文件系统单目录文件数量限制。

## 5. 处理建议

- 上传前改名：在 `uploadReady()` 调用 `DCContext.setFileName()`。
- 上传后解析：放在 `uploadSuccess()`，并考虑耗时任务是否需要异步化。
- 上传失败：在 `uploadError()` 撤销前置业务记录，保证幂等。
- 模板等临时上传 / 下载：官方建议使用全局 `tmp` DC。
- 含重要隐私信息：用 `-` 前缀声明标准加密 DC。
- 大规模存储：提前规划 `groupValue` 和 `fileValue`，可使用对象 ID、操作者账号等稳定变量。

## 6. 安全边界

- 下载权限在 `downloadValidate()` 明确校验，不能只依赖 URL 难猜。
- 文件名、扩展名、MIME 类型和内容均视为不可信输入。
- 防止路径穿越；不要把用户输入直接拼接成本地文件路径。
- 加密前原文处理不得把敏感内容写入普通日志或未加密临时目录。
- `downloadContent()` 返回的流必须明确关闭责任，当前版本行为需通过示例和 JavaDoc 确认。
- 上传成功回调可能重复或在失败恢复后再次执行，业务处理要幂等。
- 全局 DC 会扩大跨 App 访问面，启用前记录调用方和授权规则。
- 匿名下载能力必须单独核对官方 `contentTokenId` 示例，不自行拼装公开 URL。

## 7. 标准上传与下载

官方 Vue 上传组件使用 `uf` 接口，必要参数为：

```text
uf?sid={sid}&appId={appId}&repositoryName={repositoryName}&groupValue={groupValue}&fileValue={fileValue}
```

`awsui-upload-file` 支持文件数量、大小、允许或禁止的扩展名、拖拽、只读、上传前拦截及成功、超限、失败和进度事件。前端限制只改善体验，后端仍须再次验证文件名、大小、类型和权限。

下载链接必须由 `DCContext.getDownloadURL()` 获取，不要手工拼接带会话的下载 URL：

```java
DCPluginProfile profile = SDK.getDCAPI()
    .getDCProfile(appId, repositoryName);
DCContext context = new DCContext(
    user, profile, appId, groupValue, fileValue, fileName);
String downloadUrl = context.getDownloadURL();
```

上传成功后可通过 `DCMessage` 返回文件名和下载 URL 等属性，但不要返回服务器物理路径。

## 8. 临时文件

处理用户上传的临时文件时，可在 `uploadSuccess()` 中读取并处理，完成后删除。临时 DC 应保持 App 私有，即 `isCommon=false`。

生成临时文件供下载时：

1. 构造 `DCContext`。
2. 通过 `SDK.getDCAPI().write(inputStream, context)` 写入。
3. 用 `context.getDownloadURL()` 返回下载链接。
4. 在 `downloadComplete()` 中按明确的 `groupValue`、`fileValue` 条件删除临时文件。

清理逻辑必须幂等。不能因为下载未完成、用户中断或回调未触发而让临时文件永久堆积，应另有超时清理策略。

## 9. 接管输入输出流

以 `!` 开头的 `repositoryName` 表示虚拟仓库，由处理器接管读写：

- `uploadReady()` 从参数 `data` 取得客户端上传的 `InputStream`。
- `downloadContent()` 返回供客户端下载的 `InputStream`。
- 平台不为该仓库创建真实 DC 目录。

可用 `groupValue` 和 `fileValue` 区分业务类型。无法识别时设置受控的 `DCMessage` 并拒绝处理，不要默认落入某个业务分支。

流的所有权和关闭责任按当前接口说明与实现验证。不要一次性把大文件读入 `ByteArrayOutputStream`；官方示例只用于演示接口。

## 10. `contentTokenId` 匿名下载

匿名下载仅适用于确需让未登录用户通过 URL 获取文件的场景。使用 `!` 虚拟仓库，并在 7 平台的 `DCPluginProfile` 构造参数中启用 `supportToken`：

```java
profiles.add(new DCPluginProfile(
    "!publicDownload",
    TokenFileProcessor.class.getName(),
    "受控匿名下载",
    false,
    true,   // storeAdapter
    true)); // supportToken
```

下载请求使用 `df`，包含 `repositoryName`、`appId`、`contentTokenId`、`groupValue`、`fileValue` 和 `fileName`。此模式下 URL 不允许出现 `sid`，因为 `sid` 的优先级高于 `contentTokenId`。

在 `downloadContent()` 中通过 `DCContext.getContentTokenId()` 取得令牌，验证通过后反查真实文件并返回流。

令牌要求：

- 使用不可预测的随机值，不使用官方示例的固定常量。
- 绑定文件、调用范围、有效期和必要的访问次数。
- 服务端校验过期、撤销和重复使用策略。
- 日志中不打印完整令牌或匿名下载 URL。
- 无效时返回统一错误，不泄露文件是否存在。

## 11. 第三方对象存储

平台安装 S3 对象存储应用后，会接管允许适配的附件。自定义 DC 处理器要允许接管，注册 `DCPluginProfile` 时设置 `storeAdapter=true`，且处理器内的附件读写调用父类 `AbstFileProcessor` 的 `read/write`，不要绕开适配层。

自定义对象存储实现继承：

```java
com.actionsoft.bpms.server.fs.dc.cloud.AbstDCStore
```

并用 `DCStorePluginProfile` 注册。核心接口包括：

| 方法 | 用途 |
|---|---|
| `write(InputStream)` | 写入对象存储；按接口契约关闭输入流 |
| `read()` | 返回附件输入流 |
| `getDownloadURL()` | 返回对象存储下载地址 |
| `pullStoreFile()` | 拉取云端附件列表 |
| `getStoreFileHtml()` | 将拉取结果转换为展示页面 |
| `list()` | 列出父目录文件 |
| `delete()` / `delete(Object)` | 删除当前文件或指定列表项 |
| `deleteParent()` | 删除父目录下文件 |

`AbstDCStore` 对列表、删除等能力可能默认抛出 `UnsupportedOperationException`，只有声明支持 push/pull 或管理操作时才实现并开放。

对象存储实现还要处理凭证托管、服务端加密、网络超时、流式传输、内容长度、重试幂等、分页列举、批量删除边界和本地到云端迁移。

## 12. 相关 API

```text
com.actionsoft.sdk.local.api.DCAPI
com.actionsoft.bpms.server.fs.DCContext
com.actionsoft.bpms.util.UtilFile
com.actionsoft.bpms.util.UtilIO
com.actionsoft.sdk.local.api.BOAPI
```

文件操作优先使用 DC API 和处理器契约，不绕过平台直接修改 DC 目录结构。

## 13. Agent 检查清单

- 数据是否属于非结构化文件，所属 App 和访问范围是否明确。
- 仓库名是否稳定、区分大小写，并按加密、接管流和规模选择前后缀。
- 是否只覆盖必要的 `AbstFileProcessor` 钩子。
- 上传前业务变更是否在 `uploadError()` 可补偿。
- 下载权限是否在 `downloadValidate()` 校验。
- `isCommon=true` 是否确有跨 App 需求，名称是否全局唯一。
- 是否覆盖恶意文件名、大文件、并发、重复回调、加密、临时文件和清理场景。
- 是否避免直接操作平台 DC 目录。
- 下载 URL 是否通过 `DCContext.getDownloadURL()` 生成。
- 临时文件是否有下载完成清理和超时兜底清理。
- 匿名令牌是否不可预测、限时、可撤销，并确认 URL 不含 `sid`。
- 对象存储是否启用正确的 `storeAdapter`，并完整验证加密、流关闭、删除与迁移。

## 官方依据

- [DC 文件处理器](https://docs.awspaas.com/7#/article/1671425440606367745?bookId=821116598361534464)
- [应用场景](https://docs.awspaas.com/7#/article/1704745183903809537?bookId=821116598361534464)
- [开发步骤](https://docs.awspaas.com/7#/article/1704745257249603586?bookId=821116598361534464)
- [文件上传下载示例](https://docs.awspaas.com/7#/article/1704745305614123010?bookId=821116598361534464)
- [处理上传的临时文件示例](https://docs.awspaas.com/7#/article/1704745397368717314?bookId=821116598361534464)
- [下载生成的临时文件示例](https://docs.awspaas.com/7#/article/1704745455359164417?bookId=821116598361534464)
- [接管输入输出流示例](https://docs.awspaas.com/7#/article/1704745520324739073?bookId=821116598361534464)
- [自定义 contentTokenId 匿名下载](https://docs.awspaas.com/7#/article/1704745625710821378?bookId=821116598361534464)
- [第三方云存储](https://docs.awspaas.com/7#/article/1704745676411568129?bookId=821116598361534464)

资料核对日期：2026-09-02。
