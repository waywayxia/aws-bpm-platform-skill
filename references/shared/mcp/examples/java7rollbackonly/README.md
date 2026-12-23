# AWS 7.1GA 同步回滚标记试验

这里是**已撤除的临时代理**，不在 Gradle 主源码中。只服务于指定设计版的四个已办结实例及原首任务，不能当作通用插件安装。硬编码 ID 是合成试验数据，不是授权策略。实际部署时测试应用的 `pluginListener` 原本为空；验收后已恢复，不覆盖其他应用的插件。

- [RollbackPlugins](com/awspaas/user/apps/teamflow71219/RollbackPlugins.java) 注册监听。
- [RollbackListener](com/awspaas/user/apps/teamflow71219/event/RollbackListener.java) 仅匹配固定原生命令及留存实例、任务对，使用服务端票据避免直接访问和自身重入。
- [RollbackController](com/awspaas/user/apps/teamflow71219/controller/RollbackController.java) 在原生 `innerRun` 外拥有本地事务。确认连接、原生结果和预期下一待办后，检查 `rollbackOnly`。否决时返回错误并在 `finally` 回滚，恢复原请求上下文。

见[节点事件、作用域及完整实测](../../../03-扩展开发/后端/事务与异常.md#13-同步回滚标记)和[只读复验脚本](../verify_7_rollback_only.py)。重建实验需先按[模型](../7-rollback-only-model.json)替换本机应用及所有实际 ID。节点事件仅认专用业务键 `RB721-<CONTROL|MARK|ONLY|CLEAN>-<8位小写十六进制>`；注入故障按用例名在当前类加载器中只触发第一次，首轮与重提之间不可重载。无代理时填报事件会拒绝，勿重放留存对象。若代理启用期间需回退，先停新单、核对在途任务与标记并完成处置，再还原插件和应用包；回退 JAR 不会撤销已提交的标记。
