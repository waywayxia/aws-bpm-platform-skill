# CC 数据服务调用

`DataServiceAPI` 用于执行连接中心中已经定义的数据服务。Java 代码传入的是该数据服务约定的参数对象，得到平台 `ResponseObject`；底层究竟调用数据库、SOAP、HTTP 或其他连接器，由 CC 数据服务配置决定。

它与直接使用 `RDSAPI`、`HttpAPI`、`SOAPAPI` 的区别是：业务 Java 依赖数据服务 ID 和输入输出契约，而不直接依赖连接器实现。

## 1. 调用入口

实际项目确认的调用方式：

```java
String serviceId = SDK.getAppAPI()
    .getProperty(appId, "cc.payment-status.serviceId");

Map<String, Object> input = new HashMap<>();
Map<String, Object> parameters = new HashMap<>();
parameters.put("request", requestPayload);
input.put("parameters", parameters);

DataServiceAPI service = SDK.getCCAPI()
    .getDataServiceAPI(serviceId);
ResponseObject response = service.execDataService(input);
```

当前已确认的方法：

| 方法 | 用途 |
|---|---|
| `SDK.getCCAPI().getDataServiceAPI(serviceId)` | 按 CC 数据服务 ID 获取执行对象 |
| `execDataService(Map<String,Object>)` | 执行数据服务并返回 `ResponseObject` |

数据服务 ID 必须配置化，不应硬编码在 Java 类中。部署到不同环境后，即使建模 ID 一致，CC 配置和数据服务 ID 也可能不同。

## 2. 参数契约

项目样本把业务参数放在顶层 `parameters` Map 中，但键名和嵌套结构由具体数据服务定义，不是所有 `DataServiceAPI` 的固定通用协议。

开发前应记录一份契约：

| 项目 | 要求 |
|---|---|
| 数据服务 ID 配置键 | 例如 `cc.xxx.serviceId` |
| 顶层参数 | 是否需要 `parameters`、分页、认证或其他元数据 |
| 业务参数 | 名称、类型、必填、长度和空值语义 |
| 返回数据 | 成功标志、业务码、结果路径和错误结构 |
| 超时/重试 | 连接器配置、调用方策略和幂等键 |

不要因为某个 SOAP 数据服务使用 `in0`，就让 Agent 对其他数据服务也固定传 `in0`。

## 3. ResponseObject 解析

项目中的一个服务按 `data.result.out` 读取结果。这只是该服务的映射结构，安全解析应逐层检查：

```java
if (response == null) {
    throw new IllegalStateException("CC 数据服务无响应");
}

JSONObject root = response.toJSONObject();
validatePlatformResponse(root);

JSONObject data = root.getJSONObject("data");
JSONObject result = data == null ? null : data.getJSONObject("result");
String output = result == null ? null : result.getString("out");

if (output == null || output.isEmpty()) {
    throw new IllegalStateException("CC 数据服务缺少预期结果");
}
```

实际代码应先按当前 `ResponseObject` 的成功标志和错误结构判断平台执行是否成功，再解析业务结果。不要只要路径存在就判定成功。

## 4. 失败、重试和日志

- 区分服务不存在、连接器不可用、超时、平台执行错误和远端业务拒绝。
- 日志记录数据服务标识、请求号、业务键、耗时和错误分类。
- 报文可能含账号、金额、证件或银行信息，日志只保留脱敏摘要。
- 查询型服务可按退避策略重试；写服务只有具备稳定幂等键时才能自动重试。
- 不以 `null` 或空字符串掩盖失败，否则上层 Job 可能继续把业务标记为成功。

## 5. Job 中调用

项目中 `DataServiceAPI` 常由 Job 批量调用。除了普通 Job 约束，还要注意：

- 使用 `try/finally` 恢复“处理中”标识，异常不能永久锁死任务。
- App 属性中的布尔标志不能作为可靠的集群互斥锁；多节点应使用平台互斥 Job、数据库唯一锁或集群锁。
- 分批读取待处理记录，每批设置最大数量和最大执行时间。
- 每条记录保存独立请求号与状态，使失败可以单独重试。
- 不记录完整请求和响应报文。

```java
boolean marked = false;
try {
    acquireClusterSafeLock();
    marked = true;
    executeBatch();
} finally {
    if (marked) {
        releaseClusterSafeLock();
    }
}
```

## 6. Agent 检查清单

- 数据服务 ID 是否来自环境配置？
- 是否记录了该数据服务真实的参数和返回契约？
- 有没有把样本的 `parameters/in0/data.result.out` 误当成全局协议？
- 是否先判断平台执行成功，再解析业务数据？
- 写调用是否有幂等键，查询重试是否有次数和退避？
- Job 锁是否支持集群，并能在异常后释放？
- 日志是否避免输出完整敏感报文？

## 关联

- SDK 和 CC 入口：[SDK与API索引.md](./SDK与API索引.md)
- RDS：[CC外部数据源.md](./CC外部数据源.md)
- HTTP/SOAP：[CC-HTTP与SOAP调用.md](./CC-HTTP与SOAP调用.md)
- 定时任务：[定时任务.md](./定时任务.md)

资料核对日期：2026-09-23。本文只确认 `getDataServiceAPI(serviceId)` 和 `execDataService(Map)`；参数、响应路径及底层连接器由具体 CC 数据服务决定。
