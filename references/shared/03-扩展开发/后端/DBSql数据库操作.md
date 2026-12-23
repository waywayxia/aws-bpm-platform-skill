# DBSql 数据库操作

> [7.1GA 流程事务实测](./事务与异常.md#11-71ga-流程事务实测)：绑定本地事务时 `DBSql.open()` 可能复用平台连接，不能自行提交或关闭。`TASK_AFTER_CREATED` 报错也不一定阻断办理。

本文面向 AWS PaaS 服务端扩展，说明如何使用平台数据库工具类 `com.actionsoft.bpms.util.DBSql` 完成查询、写入、批处理和显式事务。内容依据 AWS PaaS V7.2.1 JavaDoc（文档更新日期 2026-07-21）整理。

`DBSql` 是平台对 JDBC 的简化封装，不是 `SDK` 的 getter API。它会代管 `Statement`、`PreparedStatement` 和 `ResultSet` 的创建、遍历辅助与关闭；业务代码仍应把数据库访问封装在 DAO 中，不要把 SQL 散落在 Controller、事件监听器或定时器里。

## 1. 什么时候使用

使用边界：

1. 流程、任务、BO、组织等平台对象的常规操作，优先使用对应 Java SDK，让引擎维护状态、事件、权限和关联数据。
2. 需要直接执行 SQL 时，使用 DAO + `DBSql`，并由调用方明确表结构、数据约束和事务边界。
3. 本文只说明 `DBSql` 的通用能力，不定义具体业务场景所涉及的物理表、数据关系或执行顺序。

`DBSql` 只负责执行 SQL。它不会替调用方维护流程状态机、任务轨迹、BO 关联、附件对象、缓存或搜索索引。

## 2. 两套参数绑定方式

### 2.1 问号占位符

SQL 使用 `?`，参数按顺序放入 `Object[]`。`update` 的签名明确接收 `Object[]`，查询方法通常是 `Object... args`。

```java
import com.actionsoft.bpms.commons.database.RowMap;
import com.actionsoft.bpms.util.DBSql;

String sql = "SELECT ID, ORDER_NO, OWNER FROM APP_ORDER WHERE ORDER_NO = ?";
List<RowMap> rows = DBSql.getMaps(sql, new Object[]{orderNo});

int affected = DBSql.update(
    "UPDATE APP_ORDER SET OWNER = ? WHERE ID = ?",
    new Object[]{ownerUid, orderId}
);
```

### 2.2 命名参数

SQL 使用 `:参数名`，值由 `Map<String, Object>` 提供。参数名区分大小写，JavaDoc 建议统一使用大写。

```java
Map<String, Object> params = new HashMap<>();
params.put("OWNER", ownerUid);
params.put("STATE", "OPEN");

List<RowMap> rows = DBSql.getMaps(
    "SELECT ID, ORDER_NO FROM APP_ORDER "
        + "WHERE OWNER = :OWNER AND STATE = :STATE",
    params
);
```

值可以绑定，表名、列名、排序方向和 SQL 片段不能绑定。动态表名或字段名必须来自代码常量或经过校验的白名单，不能直接拼接请求参数。

不要使用不带参数的 `update(String)`、`batch(String[])` 等 Statement 重载拼接外部输入；JavaDoc 也将这些调用标为不推荐。

## 3. 高频查询

| 目标 | 方法 | 空结果行为 |
|---|---|---|
| 第一行第一列字符串 | `getString(...)` | 返回空字符串 |
| 第一行整数/长整数/小数 | `getInt(...)`、`getLong(...)`、`getDouble(...)` | 返回 `0` |
| 第一行时间戳 | `getTimestamp(...)` | 返回 `null` |
| 第一行键值数据 | `getMap(...)` | 返回 `RowMap` 或 `null` |
| 多行键值数据 | `getMaps(...)` | 返回非空 `List<RowMap>`，无记录时为空列表 |
| 单列简单类型列表 | `getList(sql, Class<T>, Object...)` | 返回值列表 |
| 第一行映射为对象 | `getObject(sql, RowMapper<T>, Object...)` | 返回对象或 `null` |
| 多行映射为对象 | `query(sql, RowMapper<T>, Object...)` | 返回对象列表 |

`RowMap` 位于 `com.actionsoft.bpms.commons.database`，实现了 `Map<String, Object>`，并提供 `getString`、`getInt`、`getLong`、`getDouble`、`getDate` 和 `getTimestamp`。

空结果时 `getString` 返回空字符串、数值方法返回 `0`，无法区分“没有记录”和“记录值确实为空或为 0”。需要区分时先用 `getMap` 判断是否为 `null`：

```java
RowMap row = DBSql.getMap(
    "SELECT AMOUNT FROM APP_ORDER WHERE ID = ?",
    new Object[]{orderId}
);
if (row == null) {
    // 没有该记录
} else {
    double amount = row.getDouble("AMOUNT");
}
```

旧重载 `getList(String, Map)` 与 `getList(Connection, String, Map)` 已过时；多行 Map 查询使用 `getMaps(...)`。

### 3.1 映射为业务对象

```java
import com.actionsoft.bpms.commons.database.RowMapper;

List<OrderRecord> orders = DBSql.query(
    "SELECT ID, ORDER_NO, OWNER FROM APP_ORDER WHERE STATE = ?",
    new RowMapper<OrderRecord>() {
        @Override
        public OrderRecord mapRow(ResultSet rs, int rowNum) throws SQLException {
            OrderRecord order = new OrderRecord();
            order.setId(rs.getString("ID"));
            order.setOrderNo(rs.getString("ORDER_NO"));
            order.setOwner(rs.getString("OWNER"));
            return order;
        }
    },
    "READY"
);
```

复杂结果还可以使用：

- `RowCallbackHandler`：逐行处理，无返回值；
- `ResultSetExtractor<T>`：处理整个结果集并返回一个对象；
- `ResultSetHandler`：处理整个结果集，无返回值。

大量数据应分页或逐行处理，不能默认一次 `getMaps` 把整表装入内存。`DBSql` 本身没有分页参数，分页 SQL 必须按目标数据库语法生成并在目标环境验证。

## 4. 写入与影响行数

参数化写入统一使用 `update`：

```java
Map<String, Object> values = new HashMap<>();
values.put("ID", orderId);
values.put("ORDER_NO", orderNo);
values.put("OWNER", ownerUid);

int affected = DBSql.update(
    "INSERT INTO APP_ORDER (ID, ORDER_NO, OWNER) "
        + "VALUES (:ID, :ORDER_NO, :OWNER)",
    values
);
if (affected != 1) {
    throw new IllegalStateException("写入数量异常: " + affected);
}
```

`update` 支持 `INSERT`、`UPDATE`、`DELETE` 以及 DDL，返回受影响行数，数据库访问、参数或 SQL 错误抛出 `AWSDataAccessException`。业务代码应校验影响行数，特别是按条件更新和删除。

### 4.1 根据字段 Map 生成 INSERT

`getInsertStatement(tableName, paraMap)` 可以根据字段 Map 生成带命名参数的插入 SQL：

```java
Map<String, Object> row = new LinkedHashMap<>();
row.put("ID", orderId);
row.put("ORDER_NO", orderNo);
row.put("OWNER", ownerUid);

String sql = DBSql.getInsertStatement("APP_ORDER", row);
int affected = DBSql.update(sql, row);
```

这里的表名和 Map 的键都会影响 SQL 结构，因此必须来自受控的表/字段白名单。不要把接口提交的任意 JSON 键直接交给该方法。

## 5. 批处理

命名参数批处理优先使用：

```java
List<Map<String, ?>> batchValues = new ArrayList<>();
for (OrderRecord order : orders) {
    Map<String, Object> row = new HashMap<>();
    row.put("ID", order.getId());
    row.put("ORDER_NO", order.getOrderNo());
    row.put("OWNER", order.getOwner());
    batchValues.add(row);
}

int[] counts = DBSql.batchUpdate(
    "INSERT INTO APP_ORDER (ID, ORDER_NO, OWNER) "
        + "VALUES (:ID, :ORDER_NO, :OWNER)",
    batchValues
);
```

需要逐条设置 `PreparedStatement` 参数时，可使用 `batch(sql, BatchPreparedStatementSetter)`；该接口要求实现：

```java
int getBatchSize();
void setValues(PreparedStatement ps, int index) throws SQLException;
```

批处理返回的 `int[]` 遵循 JDBC 批处理结果语义，除具体影响行数外还可能出现 `SUCCESS_NO_INFO`；不能简单要求每项都大于 `0`。遇到 `EXECUTE_FAILED` 或抛出异常时按事务策略处理。

不推荐把每条值直接拼成 SQL 后调用 `batch(String[])`。

## 6. 连接和事务

DBSql 方法分为两类：

| 调用方式 | 连接责任 |
|---|---|
| 不传 `Connection` | 从当前 AWS 主数据库连接池自动获取并释放，适合单条独立操作 |
| 传入 `Connection` | 复用指定连接，只有事务所有者负责提交、回滚和释放 |

显式事务模板：

```java
import java.sql.Connection;
import java.sql.SQLException;

public void saveOrder(OrderRecord order, List<OrderItem> items) throws Exception {
    Connection conn = DBSql.open();
    if (conn == null) {
        throw new SQLException("没有可用的 AWS 主库连接");
    }

    boolean oldAutoCommit = conn.getAutoCommit();
    try {
        conn.setAutoCommit(false);

        DBSql.update(conn, ORDER_INSERT_SQL, order.asParams());
        DBSql.batchUpdate(conn, ORDER_ITEM_INSERT_SQL, toItemParams(items));

        conn.commit();
    } catch (Exception e) {
        try {
            conn.rollback();
        } catch (SQLException rollbackError) {
            e.addSuppressed(rollbackError);
        }
        throw e;
    } finally {
        try {
            conn.setAutoCommit(oldAutoCommit);
        } catch (SQLException ignored) {
            // 记录日志；不能覆盖原业务异常
        }
        DBSql.close(conn);
    }
}
```

同一事务中的所有语句都必须调用带 `Connection` 的重载。只要其中一条漏传连接，就可能在另一个连接中独立提交，导致看似有事务、实际无法整体回滚。

不要在数据库事务中执行外部 HTTP 请求或长时间文件传输；事务范围应只包含必须保持原子性的数据库操作。

## 7. 数据库兼容辅助方法

| 方法 | 用途 |
|---|---|
| `getDBDateFunction()` | 取得当前数据库的服务器时间函数 |
| `getDBFunctionOfDate(...)` | 把 `YYYY-MM-DD` 转为当前数据库识别的日期表达式 |
| `getDBFunctionOfDatetime(...)` | 把日期时间字符串转为当前数据库识别的表达式 |
| `getDBFunctionOfNullAndNotNull(...)` | 生成普通字段空/非空判断片段 |
| `getDBFunctionOfDateIsNullAndNotNull(...)` | 生成日期字段空/非空判断片段 |
| `convertLike(...)` | 转义 LIKE 查询中的通配符 |
| `isExists(tableName, fieldName)` | 检查表及字段是否存在 |
| `nextSequenceNum(...)` | 取得平台维护的命名序列值 |
| `nextSequenceStr()` | 生成 36 位不重复字符串 |

日期时间值优先作为 JDBC 参数传入；只有确实需要拼装数据库函数时才使用日期辅助方法。

## 8. Agent 实现检查单

- 先判断是否已有 SDK/BO API；平台对象的常规操作优先走业务 API。
- 默认使用参数化 SQL；不得把用户值拼进 SQL。
- 表名、字段名、排序和 SQL 片段只能来自白名单。
- 明确选择 `? + Object[]` 或 `:名称 + Map`，不要混用。
- 区分 `getMap` 的 `null` 与标量方法的空字符串/`0`。
- 多语句事务始终复用同一个 `Connection`，失败回滚，最终 `DBSql.close(conn)`。
- 检查单条和批量影响结果，不把“未抛异常”视为数据正确。
- 限制查询列数、记录数和批次大小；大表不得一次加载。
- 不根据对象名称猜测平台物理表；使用直接 SQL 前必须确认目标版本的表结构和约束。

## 9. 参考

- [DBSql JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/util/DBSql.html)
- [SDK 与 API 索引](./SDK与API索引.md)
