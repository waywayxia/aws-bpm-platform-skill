# AC 访问控制

AC（Access Control）是 AWS PaaS 提供的通用 RBAC 授权模型。一个 AC 权限由三部分组成：受保护的资源（Resource）、可被授权的分配对象范围（Assignment Object）和访问模式（Access Mode）。

典型场景：订单取消、投票范围、文件夹读写等。若普通建模权限或现有 `PermAPI` 已能满足需求，不要重复开发 AC 插件。

## 1. 三元模型

| 要素 | 含义 | 示例 |
|---|---|---|
| Resource | 被保护的业务资源 | 订单记录、文件夹、投票 |
| Assignment Object | 可获得授权的对象类型 | 单位、部门、角色、团队、用户 |
| Access Mode | 对资源的动作权限 | 查看、编辑、取消、自定义权限1 |

同一 AC 资源可以定义多个访问模式，并把模式授权给指定范围的用户或组织对象。资源实例 ID 由业务侧传入，权限查询时必须保持稳定。

## 2. 注册后端资源

在 App 的 `PluginListener.register` 中注册 `ACPluginProfile`：

```java
ACAccessMode[] accessModes = {
    new ACAccessMode("查看", 0),
    new ACAccessMode("取消", 1)
};
String[] assignmentTypes = {
    ACPluginProfile.ASSN_TYPE_COMPANY,
    ACPluginProfile.ASSN_TYPE_DEPARTMENT,
    ACPluginProfile.ASSN_TYPE_ROLE,
    ACPluginProfile.ASSN_TYPE_TEAM,
    ACPluginProfile.ASSN_TYPE_USER
};
profiles.add(new ACPluginProfile(
    "order.cancel",
    "订单权限",
    assignmentTypes,
    accessModes,
    false,
    true));
```

官方注册参数为：

```text
resourceType, resourceName, assignmentTypes,
accessModes, isolationCompany, orgAdminSecurity
```

官方示例和 `ACPluginProfile` 公开 JavaDoc 的完整参数含义仍应在目标版本确认。注册类编译为 JAR 后放入 App 的 `lib` 目录，并在应用配置中注册扩展插件类。

## 3. 前端资源与打包

AC 示例的前端工程使用 Vue3、TypeScript、Vite、Element Plus（PC）和 Vant UI（移动端）。开发完成后按资源类型执行：

```text
vite build --config vite-config/vite.config.packages.design.ts
vite build --config vite-config/vite.config.packages.pc.ts
vite build --config vite-config/vite.config.packages.mobile.ts
```

分别打包设计资源、电脑端资源和移动端资源，再随 App 分发。开发环境和具体工程包以官方前端项目为准，本地文档不把示例目录当成固定路径。

打包产物放入 App 模块的 `web/<模块名>/<目录名>/` 后，用 `deployWebResources` 部署即可按 URL 前缀访问，详见 [Gradle脚手架与热部署.md](./Gradle脚手架与热部署.md) §6.1。

## 4. 设计边界

- `resourceType` 和资源 ID 应稳定、全局可识别；不同业务不要复用同一资源类型。
- `Access Mode` 的数字值应在资源生命周期内保持不变，新增权限追加新值，不随意重排。
- `isolationCompany`、`orgAdminSecurity` 涉及组织隔离和管理员安全范围，必须在目标版本及目标租户中验证。
- 前端打开 AC 授权界面只负责交互；后端实际业务操作仍需再次执行权限校验，不能信任浏览器传入的“已授权”状态。
- 不把权限对话框 URL、Session 或资源敏感信息写入日志。

## Agent 检查清单

- 是否已经明确 Resource、Assignment Object 和 Access Mode？
- 是否区分资源定义、授权管理和业务操作时的最终鉴权？
- 是否在唯一 `PluginListener` 中注册 `ACPluginProfile` 并把 JAR 放入正确 App？
- 是否按目标版本核对构造参数、组织隔离和管理员安全策略？
- PC、移动和设计端资源是否分别打包并随 App 分发？
- 业务接口是否在服务端重新校验资源 ID、用户身份和操作权限？

## 官方依据

- [AC 访问控制](https://docs.awspaas.com/7#/article/1705099734271983617?bookId=821116598361534464)
- [应用场景](https://docs.awspaas.com/7#/article/1705099935640518658?bookId=821116598361534464)
- [开发步骤](https://docs.awspaas.com/7#/article/1705099970381938689?bookId=821116598361534464)
- [代码示例](https://docs.awspaas.com/7#/article/1705100001809858561?bookId=821116598361534464)
- [AWS PaaS Java SDK JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/index.html)（`ACPluginProfile`、`ACAccessMode`）

资料核对日期：2026-09-02。
