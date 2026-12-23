# App 属性与运行配置

`SDK.getAppAPI()` 提供应用上下文、App 属性和应用状态等能力。实际项目中，App 属性常用于保存不同环境的连接配置 ID、服务 ID、功能开关和其他低频配置；它不是密钥保险箱、业务数据表、分布式缓存或集群锁。

## 1. 常用入口

```java
import com.actionsoft.sdk.local.SDK;
import com.actionsoft.apps.resource.AppContext;

String value = SDK.getAppAPI().getProperty(appId, propertyKey);
AppContext context = SDK.getAppAPI().getAppContext(appId);
boolean active = SDK.getAppAPI().isActive(dependencyAppId);
```

项目中已验证的方法：

| 方法 | 用途 | 必须处理的边界 |
|---|---|---|
| `getProperty(appId, key)` | 读取 App 属性字符串 | 属性未配置、空字符串、格式不合法 |
| `setProperty(appId, key, value)` | 更新 App 属性 | 写权限、并发覆盖、失败和多节点可见性 |
| `getPropertyBooleanValue(appId, key, defaultValue)` | 读取布尔属性并提供默认值 | 只在目标版本依赖确认该签名后使用 |
| `getAppContext(appId)` | 读取 `AppContext` | App 不存在、未安装或不可用时处理空值/异常 |
| `isActive(appId)` | 判断目标 App 是否启用 | 启用不表示其服务调用一定成功 |

`callASLP/asynCallASLP` 属于应用服务调用，见 [自定义服务接口.md](./自定义服务接口.md)，不在本文重复。

## 2. 读取配置

配置读取应集中封装，统一处理缺失和格式错误：

```java
public final class AppSettings {
    private static final String APP_ID = "com.example.app";

    private AppSettings() {
    }

    public static String required(String key) {
        String value = SDK.getAppAPI().getProperty(APP_ID, key);
        if (value == null || value.trim().isEmpty()) {
            throw new IllegalStateException("Missing app property: " + key);
        }
        return value.trim();
    }
}
```

适合放入 App 属性的内容：

- CC 连接配置 ID、数据服务 ID、远端服务基础地址；
- 每个环境不同的模型或资源引用；
- 低频修改的功能开关、阈值和展示配置；
- 非敏感、体量小的应用级配置。

调用方应明确配置是“必填”还是“可选并带默认值”。禁止让缺失值一路传到 SQL、URL、模型 ID 或外部调用处才报难以定位的错误。

## 3. 更新配置

```java
SDK.getAppAPI().setProperty(APP_ID, "sync.last.success", timestampText);
```

虽然项目中存在用 App 属性保存游标、Token 和任务执行标志的历史写法，但不应自动当作推荐方案：

- `setProperty` 是配置写入，不适合高频业务状态、逐条处理进度或大 JSON。
- 读后再写通常不是原子比较更新；并发请求可能互相覆盖。
- 布尔属性不能作为集群锁。多节点互斥应使用平台互斥 Job、数据库唯一约束/锁或经确认的集群锁。
- 不要依赖 App 属性实现可靠队列、精确计数、租约和断点续传。
- 更新运行配置应保留操作者、原因和旧值等审计信息；敏感值不能写入普通日志。

需要查询、事务、历史和并发控制的数据，应放入有明确模型与约束的 BO 或自建表。短期缓存使用合适的 Cache；调度互斥见 [定时任务.md](./定时任务.md)。

## 4. 敏感信息

普通 App 属性不应直接保存：

- 密码、`secret`、私钥；
- 长期有效的 Access Token、Refresh Token；
- 用户 Session；
- 可直接调用外部系统的完整认证报文。

凭据应使用平台或部署环境提供的安全配置/密钥管理能力，并限制读取权限、支持轮换。若受现有平台能力限制暂时只能通过 App 属性保存，至少做到不进入源码和日志、最小权限、到期轮换，并把该限制登记为技术风险；这不等于普通 App 属性已经具备安全存储保证。

## 5. 应用依赖与状态

跨 App 读取配置或调用服务前，应显式声明应用依赖，并区分三个问题：

1. `getAppContext(appId)` 能否找到应用；
2. `isActive(appId)` 是否启用；
3. 目标 App 的具体 ASLP、资源或连接是否真正可调用。

```java
if (!SDK.getAppAPI().isActive(dependencyAppId)) {
    // 按业务选择跳过、降级或明确失败。
    return;
}

AppContext dependency = SDK.getAppAPI().getAppContext(dependencyAppId);
if (dependency == null) {
    return;
}
```

“应用已启用”不是健康检查，也不保证远端网络、连接器或下游服务可用。强依赖应快速失败并给出可定位的配置名；可选依赖要设计明确的降级行为。

## 6. 配置键规范

- App ID 使用常量，不在业务类中散落相同字符串。
- 配置键使用稳定、可读的命名，例如 `integration.erp.ccId`、`feature.xxx.enabled`。
- 不用显示名称、模型名称或中文描述充当长期协议键。
- 为每个键记录用途、类型、是否必填、默认值、是否敏感、修改是否需重启。
- 生产、测试环境保持相同键名，只配置不同值；不要在代码里判断环境名称后选择硬编码地址。
- 属性值需要 JSON 时，应校验版本和字段，不能假设旧 JSON 永远兼容。

## 7. Agent 检查清单

- 是否把环境差异提取为配置，而不是硬编码地址、模型 ID 或连接 ID。
- 是否处理属性缺失、空白和格式错误，并给出不包含敏感值的错误信息。
- 是否误把 `setProperty` 当作业务表、缓存、队列或集群锁。
- 是否把密码、Token、Session 或私钥写入普通 App 属性或日志。
- 跨 App 访问是否声明依赖，并处理未安装、未启用和调用失败。
- 修改配置是否会影响所有节点和正在运行的任务；目标版本的生效时机是否已验证。

本文的调用方式来自实际 AWS 7 项目；返回值、权限和集群可见性的精确行为仍以目标版本 JavaDoc及运行验证为准。
