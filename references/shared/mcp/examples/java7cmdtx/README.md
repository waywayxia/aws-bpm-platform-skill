# 本机 7.1GA 原生办理事务试验夹具

仅作实验留档，**不在 Gradle 运行源码目录，禁止直接作为全局插件部署**。本次限定一个设计版、六个合成实例及其首任务，且仅 WRAP 三笔进入代理。活动任务必须属于发起人本人，原生分派仍执行平台检查。硬编码 ID 均为已办结验收数据，不是可复用授权配置。

- [临时注册](com/awspaas/user/apps/teamflow71219/CmdTrialPlugins.java)只使用测试应用原本为空的 `pluginListener`。已有 Plugins 的应用不可直接替换。
- [监听器](com/awspaas/user/apps/teamflow71219/event/CmdTrialListener.java)只记录测试事件编号、参数个数、类型及结果枚举，不保存原始响应、意见或 SID。
- [同步事务入口](com/awspaas/user/apps/teamflow71219/controller/CmdTrialController.java)要求同一请求的服务端一次性票据，固定原始命令、保留原用户、重走 `innerRun`，`finally` 清理。仅接受本试验的单下一节点，不能覆盖任意流程；对未知响应按未确认处理。
- [异常对照](com/awspaas/user/apps/teamflow71219/controller/CmdTrialError.java)为单独的管理员异常 CMD，不写数据。它只证明未捕获异常触发事件 5，不代表原生办理内部的异常一定外抛。

测试后已恢复原 `manifest.xml` 并移除上述四个类，重新构建、重载并核对运行包。按[事务专题](../../../03-扩展开发/后端/事务与异常.md#12-原生页面办理与-cmd-监听)与[复验脚本](../verify_7_cmd_tx.py)回读；不会触发重新办理。
