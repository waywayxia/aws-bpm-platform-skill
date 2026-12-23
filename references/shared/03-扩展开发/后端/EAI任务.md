# EAI 任务

EAI 任务是 AWS PaaS 的统一待办方案。外部系统或本地 Java 代码创建任务后，任务可以出现在流程中心和移动端待办列表，并通过行为处理类提供打开 URL、标题、图标、颜色和分组等展示行为。

## 1. 创建、完成、删除

通过 `TaskAPI` 创建：

```java
EAITaskInstance task = SDK.getTaskAPI().createEAITaskInstance(
    "外部系统", "outer-0001", "creator", "target",
    "待处理事项", "{\"url\":\"https://example.com/task/1\"}", 1);
```

| 参数 | 约束 |
|---|---|
| `applicationName` | 外部系统简称，最长 36 字符，全平台唯一 |
| `outerId` | 外部系统任务 ID，最长 64 字符 |
| `createUid` / `targetUid` | 合法 AWS 用户账号 |
| `title` | 任务标题，最长 255 字符 |
| `actionParameter` | JSON 字符串，最长 255 字符，由行为类解释 |
| `priority` | `0` 低、`1` 无、`2` 中、`3` 高 |

状态操作：

```java
SDK.getTaskAPI().completeEAITask("外部系统", "outer-0001");
SDK.getTaskAPI().deleteEAITask("外部系统", "outer-0001");
```

API 也提供按 EAI 实例 ID 操作的重载。创建、完成、删除应使用稳定的 `(applicationName, outerId)` 幂等键，重复调用行为以目标版本 JavaDoc 和实测为准。

## 2. 绑定工作台行为

若任务需要在流程中心/移动端响应点击，或显示自定义标题、图标、颜色，关联 App 通过 `AppExtensionProfile` 向工作台注册：

```java
Map<String, Object> params = new HashMap<>();
params.put("applicationName", "外部系统");
params.put("behaviorClass", ExternalTaskBehavior.class.getName());
profiles.add(new AppExtensionProfile(
    "工作台->外部系统任务行为",
    "aslp://com.actionsoft.apps.workbench/registerEAIBehavior",
    params));
```

关联 App 必须依赖 `com.actionsoft.apps.workbench`，并在控制台应用配置中把当前 App 与流程中心关联；未关联时不会加载该插件。

行为类提供：

```java
ResponseObject getBehaviors(
    UserContext user,
    List<EAITaskInstance> instances)
```

返回 `ResponseObject` 中的 `behaviors` Map，以任务 ID 为键。每个行为可包含：

| 键 | 含义 |
|---|---|
| `font-color` | 字体颜色 |
| `background-color` | 行背景颜色 |
| `icon` / `icon-title` | 16×16 图标及提示 |
| `title` | 展示标题 |
| `url` | 点击打开地址，支持 `@` 公式 |
| `type` | 待办分组类型 |

`actionParameter` 是外部系统与行为类之间的 JSON 契约。解析前要校验字段、URL 协议和允许的域名，避免开放重定向和脚本注入。

## 3. SSO 与移动端

外部任务 URL 通常需要 AWS SSO 单点登录，使用户免登录处理外部表单；URL 还应能在手机浏览器中使用。SSO、URL 签名、过期时间和回调安全不能仅由 EAI 任务插件推断，应按实际集成方案设计。

## Agent 检查清单

- `applicationName` 是否全平台唯一且与行为注册完全一致？
- `outerId` 是否是外部系统稳定 ID，并能安全重试？
- `actionParameter` 是否限制长度、格式、URL 域名和敏感字段？
- 是否声明工作台依赖并完成控制台关联？
- 完成/删除操作是否与外部系统状态同步、可重试、可审计？
- 外部 URL 是否完成 SSO 和移动浏览器兼容验证？

## 官方依据

- [EAI 任务](https://docs.awspaas.com/7#/article/1705114039323262977?bookId=821116598361534464)
- [应用场景](https://docs.awspaas.com/7#/article/1705114077428514818?bookId=821116598361534464)
- [开发步骤](https://docs.awspaas.com/7#/article/1705114111599509506?bookId=821116598361534464)
- [代码示例](https://docs.awspaas.com/7#/article/1705114142159208449?bookId=821116598361534464)
- [AWS PaaS Java SDK JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/index.html)（`TaskAPI`、`EAITaskInstance`）

资料核对日期：2026-09-02。
