# 组织、权限与身份 API

本文整理 `UserContext`、`ORGAPI`、`PermAPI` 和 `PortalAPI` 的高频服务端用法。三类问题必须分开：组织 API 回答“用户属于谁”，权限 API 回答“用户能做什么”，会话和用户上下文回答“本次请求是谁”。

## 1. 入口和职责

| 对象 | 入口 | 职责 |
|---|---|---|
| `UserContext` | `UserContext.fromSessionId(sid)` / `UserContext.fromUID(uid)` | 构造服务端用户上下文 |
| `ORGAPI` | `SDK.getORGAPI()` | 用户、单位、部门、角色、岗位、团队及兼任关系 |
| `PermAPI` | `SDK.getPermAPI()` | AC、BO、流程启动、导航、移动端及保密级别权限判断 |
| `PortalAPI` | `SDK.getPortalAPI()` | 会话、Token、门户导航、在线用户、个人资料和反馈页 |

`PortalAPI` 没有 `getUserContext(uid)`。已登录请求优先从可信会话构造上下文：

```java
UserContext userContext = UserContext.fromSessionId(sid);
```

后台任务或经过鉴权的内部逻辑可按 UID 构造：

```java
UserContext userContext = UserContext.fromUID(uid);
```

`fromUID(uid)` 只是构造该账户的上下文，不等于证明外部请求者就是该用户。Controller 或 ASLP 不能把前端传入的任意 UID 直接交给 `fromUID` 实现身份冒用。

## 2. ORGAPI 高频读取

### 用户及兼任

| 方法 | 用途 |
|---|---|
| `getUser(uid)` / `getUserByUniqueId(uniqueId)` | 读取用户对象 |
| `getUsersByUIDs(...)` | 把账号或账号别名批量转换成用户对象 |
| `getUserNames(...)` / `getUserNamesMap(...)` | 批量取得账号对应姓名 |
| `getUserAliasNames(...)` | 把账号转换为友好别名 |
| `getUserMaps(uid)` | 查询用户全部兼任信息 |
| `getUsersByDepartment(departmentId)` | 查询部门注册用户 |
| `getAllUsersByDepartment(departmentId)` | 查询部门用户并包含兼职 |
| `getUsersByRole(roleId)` | 查询角色注册用户 |
| `getUsersByRoleWithMap(roleId)` | 查询角色用户并包含兼职 |
| `getUserManager(uid)` | 逐级向上查找直属主管；无结果返回空字符串 |

默认部门/角色与兼任关系不能混用。业务需要“所有任职”时读取 `getUserMaps` 或带 `WithMap`/包含兼职的方法；只需要注册关系时使用普通查询。

### 单位、部门、角色和团队

| 方法 | 用途 |
|---|---|
| `getCompanyById` / `getCompanyByUser` | 按 ID 或用户取得单位 |
| `getDepartmentById` / `getDepartmentByUser` | 按 ID 或用户取得部门 |
| `getDepartmentListByCompanyId` | 查询单位下部门列表 |
| `getDepartmentsByCompanyId(layer, companyId)` | 按单位和层级查询部门 |
| `getRoleById/Name/No/User` | 按不同标识取得角色 |
| `getRoles/getRolesByCategory` | 查询角色列表 |
| `getTeams(uid)` | 查询用户可访问及所在/创建的团队 |
| `getTeamMembers(teamId)` | 迭代团队成员 |
| `getPositionRoles(positionId)` | 查询岗位包含的角色 |

所有单对象方法都要处理 `null`，集合和迭代器要处理空结果。不要从用户姓名反推唯一账号，也不要假设部门名称、角色名称跨单位全局唯一。

## 3. ORGAPI 写操作

`ORGAPI` 还提供单位、部门、角色、岗位、团队、用户、兼任和虚拟组织的创建、更新、注销、激活、移动和删除方法。常见方法族：

- 创建：`createCompany/createDepartment/createRole/createPosition/createTeam/createUser/createUserMap`
- 更新：`updateCompany/updateDepartment/updateRole/updateTeam/updateUser/updateUserRole`
- 状态：`activateUser/disabledUser`、`activeCompany/closeCompany`、`activeDepartment/closeDepartment`
- 删除：`removeCompany/removeDepartment/removeRole/removeTeam/removeUser/removeUserMap`
- 关系：`moveUser/addTeamMember/removeTeamMember/assertDepartmentManager/cancelDepartmentManager`

优先使用注销/停用而不是物理删除。删除组织数据会影响流程参与者解析、历史显示、权限分配和外部同步；必须先验证下级组织、在岗用户、兼任、任务和授权引用。

`changeUserPWD`、`createUser` 的密码参数属于敏感信息：不能写日志、写入源码或通过普通 URL 参数传递。面向用户本人修改密码时优先使用 Portal 的当前用户修改流程和平台密码策略。

## 4. PermAPI 权限判断

### 高频判断

| 方法 | 用途 |
|---|---|
| `havingACPermission(uid, resourceType, resourceId, accessMode[, restrict])` | 判断用户是否具有指定 AC 权限 |
| `havingBoItemModelPermission(...)` | 判断用户对 BO 字段的数据权限 |
| `havingBoModelPermission(...)` | 判断用户对子表 BO 模型的数据权限 |
| `hasBOActionExternalPermission(uid, boId(s), action)` | 判断对指定 BO 记录的操作权限 |
| `havingStartProcessPermission(uid, processDefVersionId)` | 判断流程启动权限 |
| `havingStartDWPermission(uid, appId, processGroupId)` | 判断 DW 启动权限 |
| `havingNavMenuPermission(uid, navId)` | 判断导航菜单访问权限 |
| `havingMobileAppPermission/havingMobilePolicyPermission` | 判断移动应用或策略权限 |
| `havingSecurityLevel(uid, securityLevel)` | 判断保密级别 |
| `isSystemAdministrator(uid)` | 判断平台管理员 |

```java
boolean allowed = SDK.getPermAPI().havingACPermission(
    userContext.getUID(),
    resourceType,
    resourceId,
    accessMode
);

if (!allowed) {
    throw new SecurityException("无权访问该资源");
}
```

`isSystemAdministrator` 不能成为普通业务授权的唯一判断。管理员绕过是否适用，应由具体业务和平台安全策略决定。

### 授权配置写操作

`appendACResource`、`createPermission*`、`removeAC`、`removePermission*` 会改变授权状态。尤其 `removePermission(permissionId)` 会同时删除相关资源项和分配定义，必须限制到管理端、记录审计并明确回滚方案。一般业务请求只做权限判断，不动态修改权限模型。

更完整的 AC 三元模型和注册方式见 [AC访问控制.md](./AC访问控制.md)。

## 5. PortalAPI 会话和门户

| 方法组 | 用途 | 风险 |
|---|---|---|
| `checkSession/refreshSession/closeSession` | 校验、续期和注销 Session | `checkSession` 会刷新生命周期，不是纯读取 |
| `createClientSession...` | 以账号密码创建客户端会话 | 密码和返回 SID 都是敏感凭证 |
| `checkToken/closeToken/createClientToken` | 管理客户端 Token | Token 等同会话凭证保护 |
| `queryNavList/queryNavTree/queryNavListBySysId` | 查询当前用户可访问导航 | 必须传真实用户上下文 |
| `getPortalUrl` | 取得平台 Portal 根地址 | 拼接 URL 时避免开放重定向 |
| `getUserInfo/getUserPhoto/getUserPhotoMap` | 取得用户资料和头像资源 | 头像与资料属于个人信息，按最小必要返回 |
| `saveUserInfo` | 更新当前用户个人资料 | JavaDoc明确只允许更新个人资料 |
| `get/setUserProfileItem/Schema` | 管理应用下的用户自定义配置 | 按用户+应用隔离，避免跨应用读写 |
| `getOnlineUserList/getOnlineUserCount/isOnline` | 查询在线状态 | 在线用户列表属于敏感运营信息，应限制访问 |
| `getMessagePageOf...` | 生成平台风格的反馈页面 | 文案与回跳地址不能取自不可信输入 |
| `changePasswd` | 当前用户修改口令 | 必须遵守密码策略，不记录新旧密码 |

`getTaskInstTokenUrl` 会生成无需用户 SID 即可访问任务的 URL，属于可转移访问凭证。不要写入日志、公开页面或通过不受控渠道传播；新代码优先核对 `FormAPI.getFormTokenUrl(taskInstId)`。

## 6. Agent 选型

| 需求 | 使用入口 |
|---|---|
| 获取当前已登录请求身份 | 从服务端会话构造 `UserContext` |
| 后台任务以已验证账号执行 | `UserContext.fromUID(uid)` |
| 查用户组织、角色、兼任 | `ORGAPI` |
| 判断资源、BO、流程或导航权限 | `PermAPI` |
| 创建或校验会话、门户导航和个人配置 | `PortalAPI` |
| 解析下一节点参与者 | `TaskAPI.getParticipants...` 或参与者路由，不只查组织 |

## 7. Agent 检查清单

- UID 来自可信上下文还是前端入参？
- 需求要注册关系还是包含兼职关系？
- 组织查询结果是否处理 `null`、空列表和重名？
- 是否在读取业务对象前执行了对应权限校验？
- 是否避免把 Session、Token、密码和免登录 URL 写入日志？
- 组织或权限写操作是否具备管理员授权、影响检查和审计？
- 能用注销/停用时，是否避免了物理删除？

## 参考

- [ORGAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/ORGAPI.html)
- [PermAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/PermAPI.html)
- [PortalAPI JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/sdk/local/api/PortalAPI.html)
- [UserContext JavaDoc](https://helpcdn.awspaas.com/file/file/qa/aws-api-javadoc/com/actionsoft/bpms/server/UserContext.html)

