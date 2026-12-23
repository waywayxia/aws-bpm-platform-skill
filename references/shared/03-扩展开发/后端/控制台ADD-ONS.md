# 控制台 ADD-ONS

ADD-ONS（工具附加）是出现在“全部功能 → 平台扩展”中的可插拔控制台工具，适合提高开发、实施和运维效率。它是独立 App 插件，不应承载核心业务流程。

## 1. 实现与注册

实现：

```java
com.actionsoft.bpms.commons.mvc.view.AddOnsInterface
```

核心方法返回完整 HTML 页面：

```java
public interface AddOnsInterface {
    String mainPage(UserContext context);
}
```

用 `AddOnsPluginProfile` 注册：

```java
profiles.add(new AddOnsPluginProfile(
    SampleWeb.class.getName()));
```

开发步骤：实现 `mainPage(UserContext)`，在 App 唯一 `PluginListener` 注册，编译 JAR 放入 App `lib`，在应用配置中注册插件类，然后从平台扩展入口验证。

`mainPage` 是同步页面请求，页面生成应轻量；需要长任务时提供任务提交和状态查看，不要在请求中执行不可控的数据库扫描或外部调用。

## 2. 选型与安全

- 工具应面向开发、实施或运维的明确痛点，具有独立价值后再考虑提交企业应用商店。
- 页面使用当前用户 `UserContext` 和 AWS SDK 时，仍需按最小权限校验，不因位于控制台就默认信任操作人。
- 不在示例中直接展示系统属性、密钥、环境变量、完整 SQL 或内部路径；官方示例的 `System.getProperties()` 仅用于概念验证。
- 输出 HTML 时对用户输入和业务数据进行转义，避免 XSS。

## Agent 检查清单

- 是否确实是控制台工具而非业务页面？
- 是否实现了完整 HTML 返回和 `AddOnsPluginProfile` 注册？
- 是否避免同步长耗时操作及敏感系统信息泄露？
- 是否在“全部功能 → 平台扩展”中验证资源和权限？

## 官方依据

- [控制台 ADD-ONS](https://docs.awspaas.com/7#/article/1705105708940591106?bookId=821116598361534464)
- [应用场景](https://docs.awspaas.com/7#/article/1705105766725517313?bookId=821116598361534464)
- [开发步骤](https://docs.awspaas.com/7#/article/1705105795943038978?bookId=821116598361534464)
- [代码示例](https://docs.awspaas.com/7#/article/1705105832022441985?bookId=821116598361534464)

资料核对日期：2026-09-02。
