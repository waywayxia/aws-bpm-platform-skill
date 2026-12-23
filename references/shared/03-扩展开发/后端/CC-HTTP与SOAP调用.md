# CC HTTP 与 SOAP 调用

连接中心（CC）除外部数据库外，还提供 HTTP 和 SOAP 客户端入口。本专题只记录实际项目已经确认的调用方式；其他 HTTP 方法、请求头、代理、证书和超时配置应按目标版本 JavaDoc 与 CC 配置能力核对。

## 1. HTTP GET

实际项目使用：

```java
String response = SDK.getCCAPI()
    .getHttpAPI()
    .get(url);
```

这只确认了当前版本存在 `get(String)` 用法，不代表该对象只支持 GET，也不据此臆造 `post`、请求头或文件上传签名。

构造 URL 时：

- 基础地址从 App 属性或 CC 配置读取，不写死在业务类。
- 查询参数使用 URI 构造器或正确的 URL 编码，不手工拼接。
- Token 优先放在目标接口要求的授权头；如果接口只能接受查询参数，日志必须脱敏。
- 对目标主机使用白名单，避免用户控制 URL 形成 SSRF。
- 只允许 `https`，确需内网明文 HTTP 时记录风险和网络隔离措施。

## 2. HTTP 响应与异常

```java
String body;
try {
    body = SDK.getCCAPI().getHttpAPI().get(url);
} catch (Exception e) {
    logRemoteFailure(requestId, e);
    throw e;
}

JSONObject json = parseExpectedJson(body);
validateBusinessResponse(json);
```

不要把 `e.getMessage()` 赋给响应变量后继续当 JSON 解析。网络异常、HTTP 非成功状态、JSON 格式错误和远端业务失败是不同故障，应分别记录和处理。

响应解析约束：

- 先限制响应大小，再反序列化。
- 校验必需字段、类型和取值范围。
- 不信任远端返回的文件名、URL、HTML、SQL 或模型 ID。
- 日志记录状态、耗时、请求号和脱敏摘要，不输出 Token 或完整个人数据。
- 写入本地成功状态前，确认远程响应确实表示成功。

## 3. SOAP 客户端

实际项目通过生成的服务接口取得代理：

```java
SOAPAPI soap = null;
try {
    String endpoint = SDK.getAppAPI()
        .getProperty(appId, "soap.endpoint");

    soap = SDK.getCCAPI().getSOAPAPI(endpoint);
    PartnerPort port = soap.getPort(PartnerPort.class);
    return port.invoke(requestXml);
} finally {
    if (soap != null) {
        soap.close();
    }
}
```

`PartnerPort` 是根据目标 Web Service 契约生成或提供的 Java 接口，不是 AWS 平台通用类型。生成代码和 JAXB/JAX-WS 依赖必须与平台使用的 `javax`/`jakarta` 体系兼容。

## 4. SOAP 资源和契约

- `SOAPAPI.close()` 必须在 `finally` 中调用，异常路径也要释放客户端资源。
- Endpoint、用户名、证书别名等放在 App/CC 配置中，不硬编码。
- 不把 WSDL 生成的大量第三方源码当作平台 API 文档。
- 明确 SOAPAction、命名空间、字符集、日期时区和可空字段。
- 记录请求号和业务键；请求、响应 XML 只保留脱敏后的必要片段。
- 大报文、附件和 MTOM 是否受支持必须单独验证。

## 5. 超时、重试与幂等

超时和 TLS 通常应在连接中心或客户端配置中设置，不能仅依赖业务线程无限等待。项目上线前必须验证：

- 建连、读取和整体调用超时；
- DNS、代理、证书信任和主机名校验；
- 是否自动重试，以及重试哪些异常；
- 连接池容量和闲置连接回收；
- HTTP/SOAP 客户端是否线程安全。

只有幂等查询或携带稳定幂等键的写请求才能自动重试。流程监听器和服务任务中的远程调用还需要失败补偿，参见[流程服务任务.md](./流程服务任务.md)。

## 6. Agent 检查清单

- 是否确认当前版本真实存在所用 HTTP/SOAP 方法？
- URL、Endpoint 和凭证是否来自受控配置？
- 是否防止用户控制目标地址和协议？
- HTTP 异常是否被错误当作业务响应继续解析？
- SOAP 客户端是否在异常路径关闭？
- 是否配置超时、TLS、响应大小和脱敏日志？
- 重试是否只用于幂等调用？

## 关联

- RDS 外部数据库：[CC外部数据源.md](./CC外部数据源.md)
- SDK 入口：[SDK与API索引.md](./SDK与API索引.md)
- 服务任务：[流程服务任务.md](./流程服务任务.md)
- 定时同步：[定时任务.md](./定时任务.md)

资料核对日期：2026-09-23。本文确认了项目中的 `getHttpAPI().get(...)`、`getSOAPAPI(...)`、`getPort(...)` 和 `close()`；其余签名不得据此推断。
