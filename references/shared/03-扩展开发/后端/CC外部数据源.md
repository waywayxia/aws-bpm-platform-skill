# CC 外部数据源

平台连接中心（CC）用于通过已配置的连接器访问外部数据库、HTTP、SOAP 等系统。实际项目中最常见的是通过 `RDSAPI` 查询外部关系数据库。

CC 与 `DBSql` 的边界：

- `DBSql` 默认操作当前 AWS 平台数据库或显式 JDBC 连接。
- `RDSAPI` 操作连接中心中某个 RDS 配置指向的外部数据库。
- 两者的连接、事务和故障域相互独立。

## 1. 获取 RDSAPI

连接配置 ID 不应硬编码在 Java 类中。可以保存在 App 属性里：

```java
String profileId = SDK.getAppAPI()
    .getProperty(appId, "external.rds.profileId");

if (profileId == null || profileId.trim().isEmpty()) {
    throw new IllegalStateException("未配置外部数据源");
}

RDSAPI rds = SDK.getCCAPI().getRDSAPI(profileId);
```

这里只保存 CC 配置标识，不保存数据库密码。数据库地址、账号、密码和连接参数由连接中心管理。

## 2. 常用读取和写入

实际项目确认的常用入口：

| 方法 | 返回 | 用途 |
|---|---|---|
| `getString(sql)` | `String` | 读取单个字符串值 |
| `getInt(sql)` | `int` | 读取单个整数值 |
| `getMap(sql)` | `RowMap` | 读取单行 |
| `getMaps(sql)` | `List<RowMap>` | 读取多行 |
| `update(sql, args...)` | 影响行数 | 执行参数化写入；具体重载按版本核对 |
| `open()` | `Connection` | 需要显式 JDBC 事务或 PreparedStatement 时取得连接 |

示意：

```java
RDSAPI rds = SDK.getCCAPI().getRDSAPI(profileId);
RowMap row = rds.getMap(fixedSql);
if (row != null) {
    String code = row.getString("CODE");
}
```

上例的 `fixedSql` 只能是代码内固定且无需动态值的 SQL。存在动态参数时，优先使用当前版本提供的参数重载；若读取方法没有合适重载，则通过 `open()` 获取连接并使用 `PreparedStatement`，不得字符串拼接。

## 3. 显式连接

```java
try (Connection conn = rds.open();
     PreparedStatement ps = conn.prepareStatement(
         "select CODE from EXT_TABLE where BUSINESS_KEY = ?")) {

    ps.setString(1, businessKey);
    try (ResultSet rs = ps.executeQuery()) {
        return rs.next() ? rs.getString("CODE") : null;
    }
}
```

使用 `open()` 后由业务代码关闭 `Connection`、`Statement` 和 `ResultSet`。是否允许修改自动提交、隔离级别和连接属性，应按该 CC 连接器版本与连接池配置验证。

## 4. 查询边界

- 多行查询必须有明确条件、分页或最大行数，不要无条件读取外部大表。
- `getString/getInt` 只能表达一个标量；需要判断“无记录”和数值 0 的区别时使用 `getMap`。
- 外部表名和列名必须来自服务端白名单，不能从请求参数直接拼接。
- 不使用 `select *` 作为正式接口契约；显式列出所需字段。
- 不假定外部数据库与 AWS 使用相同方言、大小写、时区和字符集。
- 记录慢查询所需的连接配置 ID、操作名和耗时，不记录密码或完整敏感参数。

## 5. 事务与一致性

本地 `DBSql` 事务不能回滚已经提交到 RDS 的写入，RDS 事务也不能回滚 BO API、组织 API、附件或流程引擎动作。

跨系统写入使用以下模式之一：

- 外部接口支持幂等键：记录请求号和处理状态后重试。
- 外部系统不支持幂等：建立本地出站表，由受控 Job 单向发送并人工补偿。
- 必须同步返回结果：设置短超时，失败则让当前业务动作明确失败，不要静默忽略。

不要仅因为两次调用位于同一个 Java `try` 块，就把它们描述为同一事务。

## 6. 可用性和安全

- 在连接中心配置连接池、连接超时、读取超时和 TLS；具体能力按连接器验证。
- Job 批量同步要设置批次大小、游标和最大执行时间。
- 页面请求不得直接执行任意外部 SQL。
- 连接失败、超时和 SQL 异常应区分记录，避免把数据库内部错误原样返回用户。
- 对外部返回值重新做长度、格式和业务范围校验，不因其来自内网就信任。

## 7. Agent 检查清单

- 目标是本地平台库还是 CC 外部库？
- CC 配置 ID 是否来自 App 配置，而不是代码硬编码？
- 动态值是否通过参数绑定？
- 连接和结果集是否在所有路径关闭？
- 查询是否有限制行数和超时？
- 是否错误地宣称本地和外部写入属于同一事务？
- 是否具备幂等、重试、补偿和可观测信息？

## 关联

- SDK 入口：[SDK与API索引.md](./SDK与API索引.md)
- 本地数据库：[DBSql数据库操作.md](./DBSql数据库操作.md)
- 流程自动节点：[流程服务任务.md](./流程服务任务.md)
- 定时同步：[定时任务.md](./定时任务.md)

资料核对日期：2026-09-23。本文的 `RDSAPI` 方法来自实际项目及当前平台代码用法，完整重载以部署版本 JavaDoc 为准。
