# 7平台跨应用cmd监听串联测试夹具

这是管理员限定、明确测试请求才生效的临时独立应用源码，使用`com.awspaas.user.apps.fix.aws7chainprobe`。不属于“7平台优化”的正式源码或分发包。

参考用户提供的Improve7Filter/Improve7Contoller模式：监听器在自己的重试参数未置位时接管原生表单JSON；Controller恢复原命令、重新触发CMD_ACCEPT，再使用监听链最终改写的cmd/参数调用fireCmd。响应加合成标记，并观察原生命令BEFORE/AFTER次数，用于证明两应用响应修改同时保留。

只有原始HTTP请求参数`aws7_chain_test=AWS7_CHAIN_VERIFY_20261208`匹配才接管；请求范围判定在此读取原始request，避免代理参数绑定过滤额外测试字段。正式业务监听不应把这个测试范围标记当作鉴权。Controller仍要求管理员、服务端当前请求测试状态，不执行客户端指定的任意原生命令。

本轮已完成两种监听注册顺序、每种单请求和4并发请求的真实验证。完成后已暂停该测试应用，监听不再注册；不要将测试夹具作为全局产品补丁持续启用。实际结果见[验收记录](../7-cross-app-listener-chain-20261208.json)。
