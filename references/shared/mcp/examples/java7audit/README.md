# 7审计合规合成样例（未部署）

[完整边界](../../../../7ga/mcp/7平台合规扩展与可选观测.md)。本目录不是审计查询服务或cmd监听器插件，不会查询真实记录、注册监听器或修改产品审计表。

- AuditProjectionFixture：固定合成事件的查看时分类示例，保留原生level和主体密级，用TEST_A/TEST_B/UNCLASSIFIED测试代码展示来源/版本、原权限域及“先过滤再计数分页”的顺序。
- AuditContractCheck：本机7 DTO、监听器签名、原生lv纯谓词及合成分页/导出一致性检查，共32项。

```sh
mcp/.venv/bin/python mcp/examples/compile_7_audit_fixture.py --platform-home ${AWS7_HOME}
```

生产不能使用本内存夹具全量读取审计历史；机构字段口径和受支持的服务端查询方式须先落实。不要仅把securityLevel传给原生body就认为会筛选，也不要在原生返回的一页上过滤后保留旧total。
