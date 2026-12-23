# 跨应用回滚标记试验夹具（7.1GA PC）

仅归档修正版代理侧源码，已从平台撤除。三个类独立编译，未依赖业务应用 JAR。`RollbackPlugins` 注册 [RollbackListener](event/RollbackListener.java)，后者仅为指定四个合成实例及首任务建立请求票据。[RollbackController](controller/RollbackController.java) 消费票据并以原身份执行固定原生命令。没有提供任意命令转发能力。

业务侧代码见 [CrossScope7](../../../通用脚手架/aws7/com.awspaas.user.apps.teamflow71219/java/com/awspaas/user/apps/teamflow71219/event/CrossScope7.java)。首轮为排除混淆，曾同时执行 `ctx.setParam(key,scope)` 和 `req.setAttribute(key,scope)`，退出时分别尝试置空和删除；留存日志中 `scope=true` 代表其中至少一处仍有引用。此目录保留的是第二轮只用请求属性的版本，**不复用首轮置空写法**。

这不是可直接安装的通用事务应用。验收时在 Map 放入线程、类加载器、连接引用仅为做身份对照，不得序列化、记录或跨请求缓存。实际方案不要对其他插件暴露原始连接。保留的实例均已办结，不能照搬 ID。专用业务键为 `XS721-<CONTROL|MARK|ONLY|CLEAN>-<8位小写十六进制>`；每类故障只在业务类加载器中注入一次，业务应用重载会重置。无代理时专用填报事件拒绝办理，不能将其挂到正式流程。上线设计应单独处理权限、配置、业务接入、重入和缺失作用域。

[完整实测和撤除顺序](../../../03-扩展开发/后端/事务与异常.md#14-跨应用事务作用域共享) · [只读复验](../verify_7_cross_scope.py)
