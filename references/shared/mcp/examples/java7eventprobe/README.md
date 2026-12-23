# AWS 7.1GA 节点结果观察试验（已撤除）

此目录是独立代理侧修正版源码，不在 Gradle 运行源码目录。只用于复盘指定七张合成测试单，不是可投产的拦截器。未安装公共 JAR 或 Java Agent。[注册](RollbackPlugins.java)只在原 `pluginListener` 为空的隔离应用中临时生效。

- [全局事件](event/ObserveCreated7.java)仅记录当前试验请求内、同实例且带任务的通知。`errorSeen` 是本试验附加的日志命中状态，**不是**平台回调参数。第二轮只检查 `isException()` 和上下文直接参数值是否为 `Throwable`，不输出业务值。
- [CMD 监听](event/RollbackListener.java)与[同步代理](controller/RollbackController.java)限定原生末次办理、首任务及用户，复用平台原生检查。CONTROL 特意不否决；其他用例在识别异常后回滚。`globalTask` 是创建通知任务与预期待办的 ID 对照，并非成功标志。
- [同步日志观察](event/FailureProbe7.java)只检查 `TaskBehavior` 指定 logger 的 ERROR 异常栈、当前线程及已限定的请求。第一轮仅检查顶层异常，漏判 RUNTIME；此处为第二轮的原因链版，最多 8 层、每层 64 帧。不是搜索日志正文，也不改变日志级别。不覆盖异步日志、无异常栈、异常已在业务代码中处理、同线程嵌套流程或通过其他 logger 记录的情形。临时添加 Appender 会影响共享 logger，未压测，不能据此上线。

实验使用 `AE721-<CONTROL|BPMN|RUNTIME|NOISE|CLEAN>-<8位小写十六进制>`。第二轮重载应用重置一次性故障，RECHECK、RENOISE 分别复用 RUNTIME、NOISE 业务键类型，以实例 ID 区分。不得重放或在其他流程注册试验类。先完成在途，再保留类文件解除平台注册、重载核实后移除代理 JAR。见[完整实验](../../../03-扩展开发/后端/事务与异常.md#15-全局回调能否识别节点异常)及[只读复验脚本](../verify_7_auto_event.py)。
