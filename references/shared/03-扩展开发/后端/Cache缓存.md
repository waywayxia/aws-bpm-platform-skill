# Cache 缓存对象

AWS Cache 是 App 内的键值缓存扩展。它适合减少数据库、配置文件等高频读取；默认以内存保存，集群部署时每个节点持有副本，由平台同步常规 `put/remove` 操作。数据不会跨节点重启持久化，平台重启后依靠 `load()` 重建。

本文讲开发者自定义 Cache 的实现与注册。平台内置的 `ProcessDefCache`、`FormCache` 和 `BOCache` 用于读取模型定义，不需要按本文方式注册，使用边界见[模型数据访问.md](./模型数据访问.md)。

## 1. 先选缓存模式

| 场景 | 建议 |
|---|---|
| 体量较小、启动时可一次装载的主数据或配置 | 不过期内存缓存 |
| 数据量大，但访问集中在少量热点对象 | 按需内存缓存，并设置容量和过期时间 |
| 数据量巨大、进程内存不适合承载 | 实现 `RedisAdapter`，切换到 Redis |
| 经常按值对象的某个属性查询 | 评估缓存索引；不要每次遍历全部值 |
| 一次需要返回大集合或复杂条件查询 | 优先查询数据库；缓存不适合替代查询引擎 |

官方示例建议不过期缓存控制在数万条量级以内，但这不是固定容量承诺。实际边界取决于对象大小、节点数、JVM 堆和访问模式，必须压测并估算内存。

## 2. 实现与注册

继承：

```java
com.actionsoft.bpms.commons.cache.Cache<K, V>
```

当前 JavaDoc 将 `K`、`V` 都约束为 `Serializable`；参与集群同步的值对象属性也必须可序列化。

最小结构：

```java
public final class BookCache extends Cache<String, BookModel> {
    public BookCache(CachePluginProfile profile) {
        super(profile);
    }

    @Override
    protected void load() {
        for (BookModel book : bookDao.listAll()) {
            // 初始化当前节点，不向其他节点重复广播初始化数据
            put(book.getId(), book, false);
        }
    }

    public static BookCache getCache() {
        return CacheManager.getCache(BookCache.class);
    }
}
```

在 App 唯一的 `PluginListener` 中注册：

```java
profiles.add(new CachePluginProfile(BookCache.class));
```

`CachePluginProfile` 也提供 `(String name, String clazz)` 构造器；缓存名称在系统中必须唯一。

关键规则：

- `load()` 负责平台启动或缓存重新初始化后的数据装载。
- `load()` 内使用 `put(key, value, false)`，避免初始化期间向其他集群节点广播每条记录。
- 正常运行中的新增、修改使用 `put(key, value)`，删除使用 `remove(key)`，让平台维护节点副本。
- 数据库、XML 或文件发生变化时，业务写路径必须同步更新或删除缓存；不要只依赖下次重启重建。

## 3. 不过期缓存

适合数量有限、读取频繁、变化不大的配置和主数据。`load()` 一次读取全部持久化记录，此后所有持久化写操作同时调用缓存：

```java
public void save(BookModel model) {
    bookDao.save(model);
    BookCache.getCache().put(model.getId(), model);
}

public void delete(String id) {
    bookDao.delete(id);
    BookCache.getCache().remove(id);
}
```

数据库写入与缓存更新的事务顺序、失败补偿和一致性窗口，官方 Cache 页面没有给出统一承诺；项目必须按自己的事务边界设计，不能假设两者原子提交。

## 4. 按需缓存与过期

大数据集只缓存被访问的对象：`load()` 保持为空，读取未命中时查询持久层再 `put`。

```java
@Override
protected void load() {
    // 按需加载，不预热全部数据
}

public static BookModel getById(String id) {
    BookCache cache = getCache();
    BookModel value = cache.get(id);
    if (value == null) {
        value = bookDao.get(id);
        if (value != null) {
            cache.put(id, value);
        }
    }
    return value;
}
```

注册时可配置：

```java
profiles.add(new CachePluginProfile(BookCache.class)
    .maxElements(1000)
    .timeToIdleSeconds(60)
    .timeToLiveSeconds(120));
```

| 配置 | 含义 |
|---|---|
| `maxElements(n)` | 最大缓存数量；达到上限后按淘汰策略移除对象，`0` 表示不限制 |
| `timeToIdleSeconds(n)` | 连续未访问达到 `n` 秒后失效 |
| `timeToLiveSeconds(n)` | 自 `put` 起达到 `n` 秒后失效 |

也可通过 `getConfiguration()` 修改配置，但应在初始化阶段完成。官方页面的动态配置片段漏写了方法调用前的点号，应写作 `getConfiguration().timeToIdleSeconds(...)`；仍以当前版本 JavaDoc 和编译结果为准。

注意：

- `get(key)` 在对象不存在或已过期时返回 `null`。
- `size()` 可能暂时包含已过期但尚未清理的对象；后续 `get` 或迭代时才会清理。
- 按需缓存适合单对象按键读取，不适合缓存频繁变化的大列表或任意组合查询结果。

## 5. 缓存索引

当业务经常按值对象属性查询且数据量较大时，可建立索引，避免遍历全部值。

| 类型 | 父类 | 约束 |
|---|---|---|
| 唯一索引 | `SingleValueIndex<K, V>` | 索引业务键不能重复 |
| 多值索引 | `ListValueIndex<K, V>` | 一个索引键可对应多个值；`V` 应正确实现 `equals/hashCode` |

示意：

```java
public final class BookNameIndex
        extends SingleValueIndex<String, BookModel> {
    @Override
    public String key(BookModel model) {
        return model.getName();
    }
}

public BookCache(CachePluginProfile profile) {
    super(profile);
    registeIndex(BookNameIndex.class, new BookNameIndex());
}

public static BookModel getByName(String name) {
    return getCache().getByIndexSingle(BookNameIndex.class, name);
}
```

官方示例中的注册方法确实拼为 `registeIndex`。不过当前公开 JavaDoc 未列出 `SingleValueIndex`、`ListValueIndex`、`CacheManager` 及索引辅助方法；它们可能来自平台运行库而非公开 SDK 清单。复制示例前必须用目标环境依赖编译确认，不能擅自改成 `registerIndex`。

索引不是免费查询：每次 `put/remove` 都要维护索引，每个索引还会增加链表或索引结构。只为高频、稳定的查询建索引，并限制单个索引键对应的对象数量。

## 6. 排序

`iterator()` 返回顺序不确定。内存缓存可提供 `Comparator<V>`：

```java
private static final Comparator<BookModel> BY_NAME =
    Comparator.comparing(BookModel::getName);

public static Iterator<BookModel> listAllByName() {
    return getCache().iteratorSorted(BY_NAME);
}
```

索引结果可按官方示例调用带 `Comparator` 的 `getByIndex(...)` 重载。排序会物化和比较结果，数据量大时不要把全缓存排序当分页查询使用。

## 7. Redis 模式

进程内缓存无法承载巨大数据集时，可把同一个 `Cache` 适配到 Redis。

### 准备与实现

1. 安装 Redis Connector App：`com.actionsoft.apps.cc.connector.redis`。
2. 在“应用开发 → 连接服务”创建 Redis 连接。
3. 把连接 ID 配到 `server.xml` 的 `redis.cc.id`。
4. 重写 `initRedisAdapter()`，返回 `RedisAdapter<K, V>`。

```java
@Override
protected RedisAdapter<String, BookModel> initRedisAdapter() {
    return new RedisAdapter<String, BookModel>() {
        @Override
        public void load() {
            // 大数据量应分批读取和写入
            putRedis(bookDao.listForWarmup());
        }

        @Override
        public String getKey(BookModel value) {
            return value.getId();
        }

        @Override
        public boolean shouldExpire() {
            return true;
        }

        @Override
        public int getExpireTime(BookModel value) {
            // 固定 TTL 加随机抖动，降低同时过期造成缓存雪崩的风险
            return 5 * 60 * 60 + (int) (Math.random() * 20 * 60);
        }
    };
}
```

`getExpireTime` 单位为秒，`0` 表示永久。`shouldExpire() == false` 也不保证数据绝不被 Redis 淘汰；仍受 Redis 的 `allkeys-lru`、`allkeys-random` 等内存策略影响。

### 切换和运维

- 实现适配器后，平台启动不会自动执行 Redis 预热。
- 在控制台“平台扩展 → Redis Connector”执行“切换到 Redis”，才会调用 `RedisAdapter.load()`。
- “重新加载”会清空对应 Redis 缓存，再执行 `RedisAdapter.load()`。
- “切换至内存”会清空对应 Redis 缓存，再执行 `Cache.load()`。
- 切换和重新加载可能影响业务，官方要求在非工作时间操作。
- 运行期新增、更新、删除仍使用 `Cache.put/remove`，不要绕过 Cache 直接写同一份 Redis 数据。

### Redis 限制

- 值以 Java 序列化对象保存；每次读取会反序列化出新对象，避免一次读取过多值导致 JVM 内存溢出。
- Redis 模式禁止调用 `iterator()` 和 `iteratorSorted(...)`，强行调用会抛出 `AWSException`。
- 索引查询可能一次返回多条值；减少单个索引键的数据量，并避免频繁大结果查询。
- 预热数据量很大时，使用分批读取和分批 `putRedis(list)`，不要一次构造超大集合。

## 8. Agent 检查清单

- Cache 是否确实比直接查询更合适，是否会把缓存误当数据库或查询引擎。
- `K`、`V` 及同步属性是否可序列化；多值索引对象是否正确实现 `equals/hashCode`。
- `load()` 是否使用 `put(..., false)`；正常写路径是否同步 `put/remove`。
- 容量、TTL、空闲失效和 JVM 内存是否经过估算与压测。
- 是否处理缓存未命中、过期、重启重建和持久层写成功但缓存更新失败。
- 是否只为高频查询建立必要索引，避免索引过多或单键大集合。
- Redis 是否已配置 Connector 和 `redis.cc.id`，切换/重载是否安排维护窗口。
- Redis 代码是否避开全量迭代，并限制反序列化对象数量。
- `CacheManager`、索引类和 `registeIndex` 是否已在目标版本依赖中编译验证。

## 官方依据

- [Cache 缓存对象](https://docs.awspaas.com/7#/article/1671425517668315138?bookId=821116598361534464)
- [应用场景](https://docs.awspaas.com/7#/article/1704794314793877506?bookId=821116598361534464)
- [开发步骤](https://docs.awspaas.com/7#/article/1704794352991404033?bookId=821116598361534464)
- [不过期缓存示例](https://docs.awspaas.com/7#/article/1704794429201907714?bookId=821116598361534464)
- [按需缓存示例](https://docs.awspaas.com/7#/article/1704794473086910465?bookId=821116598361534464)
- [缓存索引示例](https://docs.awspaas.com/7#/article/1704794502354763778?bookId=821116598361534464)
- [缓存排序示例](https://docs.awspaas.com/7#/article/1704794541655392257?bookId=821116598361534464)
- [Redis 缓存示例](https://docs.awspaas.com/7#/article/1704794576778493953?bookId=821116598361534464)
- [AWS PaaS Java SDK JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/index.html)（`Cache`、`CachePluginProfile`）

资料核对日期：2026-09-02。
