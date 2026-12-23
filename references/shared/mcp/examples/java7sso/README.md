# 7平台单点编译模板

本目录是未部署的二开参考，完整协议和本机差异见[7平台第三方单点](../../../../7ga/mcp/7平台第三方单点.md)。需要真实TicketVerifier实现和受控配置后才能形成可用登录插件。

- `Plugins.java`：注册`partner_ticket_7`，应用manifest的pluginListener指向`example.aws7sso.Plugins`。
- `PartnerTicketOauth.java`：普通客户端范围、可信映射账号、固定站内落点；不接受URL uid作为登录身份。
- `TicketVerifier.java`：项目必须实现服务端验票、state验证、租户/受众/期限、一次性消费和账号映射。用`META-INF/services/example.aws7sso.TicketVerifier`声明唯一实现。
- `OauthContractCheck.java`：25项独立契约检查，不调用SSOUtil创建会话。

从知识库根目录执行：

```sh
mcp/.venv/bin/python mcp/examples/compile_7_sso_template.py --platform-home ${AWS7_HOME}
```

无验票提供者时模板失败关闭，不能部署后期待固定测试账号自动登录。模板未覆盖冻结/锁定/完整账号策略，不替代真实协议联调。不要把外部secret、私钥或真实票据写入本目录。
