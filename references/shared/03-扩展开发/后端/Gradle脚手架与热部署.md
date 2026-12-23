# Gradle 脚手架与开发期热部署

从空目录开始搭建工程，先读[从空目录搭建 Gradle 脚手架](从空目录搭建Gradle脚手架.md)；本文接着讲已有工程的部署、热更新和排错。

本项目的 AWS 后端 Java 开发与仓库中的 `通用脚手架/aws7` Gradle 多项目工程绑定。
脚手架负责引入平台依赖、统一 Java 版本和 JAR 命名，并通过 AWS Gradle 插件把模块 JAR
上传到目标应用。IDEA Gradle 面板中的 `deployAppJar` 与命令行 Gradle Task 是同一个任务，
不依赖 IDEA 才能执行。

本文所说的“热部署”是**开发期快速编译、打包并上传应用 JAR**。它不是 JVM HotSwap 的
同义词，也不保证所有已加载类、静态对象、缓存和后台线程都能原地替换。是否立即加载新类、
何时需要停止/启动 App 或重启节点，以目标 AWS 版本和部署后的实际验证为准。

本脚手架的部署分两条独立路径，改动范围不同用的任务也不同：

| 改动内容 | 使用任务 | 章节 |
|---|---|---|
| 后端 Java 代码、App 自身资源 | `deployAppJar` | §2–§6 |
| 前端静态资源、前后端分离项目的前端产物 | `deployWebResources` | §6.1 |

## 1. 脚手架目录

当前目录结构的关键部分如下：

```text
通用脚手架/aws7/
├─ settings.gradle
├─ build.gradle
├─ common.gradle
├─ localVars.gradle
├─ gradle.properties
├─ gradlew / gradlew.bat
├─ gradle/wrapper/
├─ aws-libs/
├─ aws-ext-libs/
└─ <App 模块>/
   ├─ build.gradle 或 build.gradle.kts
   ├─ src/main/java/
   ├─ src/main/resources/
   ├─ web/<模块名>/        ← 前端静态资源，由 deployWebResources 部署
   └─ build/libs/
```

| 文件或目录 | 作用 |
|---|---|
| `settings.gradle` | 声明根工程和参与构建的 App 子模块；新模块未 `include` 时不会出现在 Gradle 面板中 |
| 根 `build.gradle` | 加载并应用 `com.raisesoft.AwsPlugin`，统一平台依赖、Java 版本、编码和 JAR 命名 |
| 模块 `build.gradle(.kts)` | 声明该模块自己的插件、依赖、测试及特殊构建设置 |
| `aws-libs/` | 编译期使用的 AWS 平台 JAR；应与目标平台版本匹配 |
| `aws-ext-libs/` | 项目额外提供的平台扩展依赖；没有需要时可以为空 |
| `localVars.gradle` | 本机部署端点及部署身份，仅供本地使用，不应提交真实密码 |
| `gradle.properties` | Gradle 行为和仓库配置；仓库口令同样不得进入共享仓库 |
| Gradle Wrapper | 固定项目使用的 Gradle 版本，优先使用 `./gradlew`，不要依赖机器全局安装的 Gradle |

当前根构建脚本对所有项目应用 AWS 插件，并对各子模块加入 `aws-libs`、`aws-ext-libs`。
子模块输出的 JAR 名固定为模块名，例如：

```text
<模块>/build/libs/<模块名>.jar
```

不要把整套 `aws-libs` 打进 App JAR。平台运行时已经提供这些类，重复打包容易造成
`LinkageError`、`NoSuchMethodError`、`IncompatibleClassChangeError` 等类加载冲突。

### 编译通过但登记流程时报错

2026-12-15，本机 6.3GA 自动化测试工具 0.10.0 在多人流程执行登记时报 500。应用日志指向 `MultiApproval.build`，异常为 `NoSuchMethodError: com.alibaba.fastjson.JSONObject.clone()Lcom/alibaba/fastjson/JSONObject;`。先前 `target.get` 读取正常，执行 `target.save` 才会构建候选路径。因此只确认 Gradle 成功和首页可打开会漏掉问题。

本机权威工程 `aws-libs` 同时含 Fastjson 1.2.71 与 1.2.83，平台 `bin/lib/json` 下为 1.2.71。分别对每份 JAR 执行下列命令，实测旧版只返回 `Object`，新版另有返回 `JSONObject` 的方法。调用方字节码要求后者，运行时未找到对应签名。不能仅凭 JAR 文件名推断 JVM 最终选择了哪一份。

```sh
javap -classpath "$JAR" com.alibaba.fastjson.JSONObject | grep 'clone('
```

本次仅修正工具内的 JSON 配置复制，改用 `JSON.parseObject(source.toJSONString())` 深复制这些简单配置，不修改平台公共依赖。重新部署后先回读登记修订号，确认尚未登记再启用。四个模型均成功登记并通过[真实审批回归](../../05-实施交付/测试与验收.md#多人评审与退回重审)。其他工程应优先核准编译依赖与实际运行版本，避免两份同名类一起进入编译路径。

## 2. `deployAppJar` 的原理

根构建脚本通过构建脚本依赖加载 AWS 插件：

```groovy
buildscript {
    dependencies {
        classpath 'com.raisesoft:AwsPlugin:<version>'
    }
}

allprojects {
    apply plugin: 'com.raisesoft.AwsPlugin'
}
```

插件读取模块名、根工程配置和 `localVars.gradle`，为模块注册 `awsdevops` 任务组。
不同 IDEA／Gradle 插件版本可能显示为 `awsdevops` 或 `AwsDevops`，以模块下实际出现的
`deployAppJar` 任务名为准。
当前脚手架可见的任务包括 `deployAppJar`、`deployLibJar`、页面/公共/Web 资源部署和
AWS 依赖导入等。任务的准确行为以当前插件版本输出的 `help --task` 为准，不根据任务名
猜测参数或目标目录。

这些任务还依赖目标平台安装并启用 `com.raisesoft.apps.devops`。本机插件先登录取得 SID，JAR 和资源上传调用该应用的 `com.raisesoft.apps.devops_deployReources`；依赖下载走 `/r/df` 和其注册的 `!szdevops` 仓库。平台应用包不是开发机上的 `AwsPlugin`，两者不能互相替代。调用链和从零搭建步骤见[搭建文档](从空目录搭建Gradle脚手架.md#1-先理解五层结构)。

已经通过 `--dry-run` 确认，`deployAppJar` 的任务链是：

```text
compileJava
    ↓
processResources
    ↓
classes
    ↓
jar
    ↓
deployAppJar
```

因此正常执行 `deployAppJar` 会从当前源码重新构建 JAR 后上传，不是简单重复上传
`build/libs` 中可能存在的旧产物。编译或打包失败时，部署步骤不会执行。

## 3. 本机部署配置

`localVars.gradle` 的结构如下，值只作为占位示例：

```groovy
ext {
    awsEndpoint = 'http://127.0.0.1:<port>'
    awsUid = '<deploy-user>'
    awsPwd = '<deploy-password>'
}
```

安全要求：

- 不在文档、源码、提交记录、命令输出或聊天消息中保存真实密码、SID 和 Token。
- `localVars.gradle` 应加入忽略规则，或改为读取环境变量/用户级 Gradle 属性。
- 开发、测试、生产使用不同身份；部署账号只授予所需应用的部署权限。
- 生产环境不应把开发机的快速部署作为正式发布流程，应使用可审计、可回滚的发布机制。
- 使用 HTTP 时凭据和制品可能以明文经过网络；跨主机部署应使用 HTTPS 或可信内网。

如果允许调整脚手架，可改为从环境变量读取，避免在文件中落真实密码：

```groovy
ext {
    awsEndpoint = System.getenv('AWS_DEV_ENDPOINT')
    awsUid = System.getenv('AWS_DEV_UID')
    awsPwd = System.getenv('AWS_DEV_PASSWORD')
}
```

## 4. JDK 与 Gradle 版本

当前脚手架将子模块的源码和目标字节码版本设为 Java 17，部署时也应让 Gradle 运行在
JDK 17 上。只设置 `sourceCompatibility = 17` 不等于 Gradle 自己正在使用 JDK 17。

> **这是 7.x 的基线。** 目标平台是 6.3GA 时，同一套脚手架结构下应为 **JDK 8 + AwsPlugin 2.5.0**，
> 平台 JAR 也不带版本号。混用会导致编译期报错或类不兼容。对照表见
> [../6.3GA开发差异.md](../../../63ga/03-扩展开发/6.3GA开发差异.md) §2。

先检查：

```bash
./gradlew --version
```

如果默认终端使用 JDK 21 之后的版本，旧版 AWS Gradle 插件可能在项目配置阶段失败，
例如只输出无法识别的版本字符串。macOS 可以在单次命令中显式指定平台 JDK 17：

```bash
JAVA_HOME=/path/to/jdk17 ./gradlew --version
```

IDEA 中应同时检查：

```text
Settings / Build, Execution, Deployment / Build Tools / Gradle / Gradle JVM
```

IDEA 项目 SDK 是 17，不代表 Gradle JVM 必然也是 17；两处都要核对。

## 5. 在 IDEA 中部署

1. 打开 Gradle 工具窗口并刷新工程。
2. 在根工程（当前显示为 `bim`）下展开目标 App 模块，不要选择根工程自己的 `Tasks`。
3. 展开目标模块的 `Tasks` → `awsdevops`；部分版本显示为 `AwsDevops`。
4. 双击 `deployAppJar`。
5. 在 Gradle 输出中确认编译、打包、上传均成功。
6. 立即调用一个只读接口或执行最小业务验证，并检查 AWS 节点日志。

当前数据迁移模块在 IDEA 中的准确路径为：

```text
bim
└─ com.awspaas.user.apps.tools.datamigration
   └─ Tasks
      └─ awsdevops
         └─ deployAppJar
```

该入口已在当前脚手架的 IDEA Gradle 任务树中确认。部署应用后端 Java 代码时使用的是
**目标 App 模块自己的 `deployAppJar`**，不是相邻模块的同名任务，也不是
`deployLibJar`、`deployPageResources` 或 `deployWebResources`：

| 任务 | 用途 | 本次后端 Java 修改是否使用 |
|---|---|---|
| `deployAppJar` | 编译、打包并上传当前 App 模块 JAR | 是 |
| `deployLibJar` | 把已准备在当前模块 `build/libs/` 的文件打包上传，不自动收集所有平台依赖 | 否；仅部署经过审核的应用依赖，不上传整套平台库 |
| `deployPageResources` | 部署页面资源 | 仅页面资源有变化时使用 |
| `deployWebResources` | 部署当前模块 `web/` 下的静态资源，含前后端分离的前端产物 | 否；前端变化时使用，见 §6.1 |
| `deployCommonResources` | 部署公共资源 | 仅公共资源有变化时使用 |

双击任务后应在同一次 Gradle 输出中看到当前模块的 `compileJava`、`processResources`、
`classes`、`jar` 和 `deployAppJar` 依次执行；如果输出指向其他模块，应立即停止并重新选择。

不要仅凭 `BUILD SUCCESSFUL` 判断功能可用。它只能证明 Gradle 任务成功结束；仍需确认
上传目标、平台加载结果和运行时行为。

## 6. 在命令行中部署

从脚手架根目录执行，使用完整的模块任务路径，避免多模块工程中部署错目标：

```bash
cd /path/to/通用脚手架/aws7

JAVA_HOME=/path/to/jdk17 \
./gradlew :<模块名>:deployAppJar --no-daemon
```

当前 MCP 后台模块的形式为：

```bash
JAVA_HOME=/path/to/jdk17 \
./gradlew :com.awspaas.user.apps.tools.mcpserver:deployAppJar --no-daemon
```

当前数据迁移模块对应的命令行形式为：

```bash
JAVA_HOME=/path/to/jdk17 \
./gradlew :com.awspaas.user.apps.tools.datamigration:deployAppJar --no-daemon
```

在 Codex 本地任务中执行部署时，应把任务权限设为可交互的 **Ask for approval**。
`deployAppJar` 除了写模块的 `build/` 目录，还会访问用户级 `~/.gradle` 缓存、启动 Java/Gradle
本地进程，并连接 `localhost` 的 AWS 部署端点。仅有工作区写权限或使用自动审批时，命令可能在
Gradle 启动前就因无法创建 `~/.gradle/...zip.lck` 而被拒绝；这不是编译错误，也不是 AWS
插件或 App 配置错误。收到部署审批时，应只授权目标模块的完整 Gradle 任务路径，不必放宽为
整机完全访问。

当前本机已验证可用的形式为：

```bash
JAVA_HOME=${AWS7_HOME}/jdk17 \
./gradlew :com.awspaas.user.apps.tools.datamigration:deployAppJar --no-daemon
```

成功输出应同时包含目标模块的 `compileJava`、`jar`、`deployAppJar`，并出现平台插件返回的
“部署成功”。随后还要等待节点日志出现目标 App 的“准备暂停”“准备启动”和“完成启动”，
才能确认平台已经重新加载 JAR。

常用的只读检查命令：

```bash
# 查看任务说明和插件识别出的部署目标
JAVA_HOME=/path/to/jdk17 \
./gradlew :<模块名>:help --task deployAppJar --no-daemon

# 只查看任务链，不编译、不上传
JAVA_HOME=/path/to/jdk17 \
./gradlew :<模块名>:deployAppJar --dry-run --no-daemon
```

`--offline` 只控制 Gradle 依赖解析是否访问仓库，不表示 `deployAppJar` 不会访问 BPM
部署端点。真正部署时不要把 `--offline` 当作网络隔离开关。

## 6.1 前后端分离项目的前端部署（`deployWebResources`）

`deployAppJar` 只负责后端 JAR。**前端产物（含 Vue 打包结果）不走 `deployAppJar`**，
而是通过当前模块自己的 `deployWebResources` 部署到平台的 Web 资源目录。

### 目录与平台同步

默认安装目录是 `apps/install/<appId>/`。前端产物放在模块 `web/<appId>/` 中，执行 `deployWebResources` 后部署到安装目录的对应位置，最终复制到 Tomcat 的 `webserver/webapps/portal/apps/<appId>/`。6.3GA 开发态由平台后台扫描器处理，默认等待间隔 5 秒，已有文件按修改时间可双向复制；本项目 Devops 的非开发态 Web 上传则主动复制到 Tomcat，前端无需再手工复制。详见[底层同步机制](../前端/前后端分离页面与SID接入.md#11-两边文件同步的底层机制)。

```text
<App 模块>/web/<appId>/index.html
  → deployWebResources
apps/install/<appId>/web/<appId>/index.html
  → 平台 Web 资源同步
webserver/webapps/portal/apps/<appId>/index.html
  → 浏览器
http://localhost:8088/portal/apps/<appId>/index.html
```

`web/` 和 `<appId>/` 两层按模块及 `_appId` 配置对应；上传根为模块 `web/<_appId>/`，根目录自身不能省略。`index.html`、`assets/` 等构建产物直接放在这一层；子目录会继续保留在 `<appId>/` 后面。

```text
<App 模块>/
└─ web/
   └─ <appId>/
      ├─ index.html
      ├─ assets/
      └─ admin/index.html
```

例如 `web/com.example.apps.demo/admin/index.html` 对应 `/portal/apps/com.example.apps.demo/admin/index.html`。多套一层 `dist/` 就会多出 `/dist/`。旧文中“上传根内目录直接对应主机根路径”的写法不适用于这里确认的 Tomcat 默认部署路径。

上传根不存在或为空时，插件可能只打印提示并返回，`BUILD SUCCESSFUL` 不能代替资源访问验证。

### 页面入口与 SID

菜单或其他由平台解析的链接可配置为：

```text
http://localhost:8088/portal/apps/com.example.apps.demo/index.html?sid=@sid
```

`@sid` 由平台在生成链接时替换成当前用户会话。前端从 URL 读取 SID，向同源 `/portal/r/jd` 提交 `sid`、`cmd` 和业务参数，便可访问 AWS 后端，无需为这条同源访问链另做登录服务。带 SID 的链接应由平台入口动态生成，不在静态 HTML 中硬编码真实会话。

前端构建需让资源地址匹配 `/portal/apps/<appId>/`；例如 Vite 可用 `base: './'`，或明确设置部署前缀。Hash 路由容易直接落在静态入口；History 路由还需验证刷新后的服务器回退配置。本地独立端口的开发服务器需设置代理，不能直接套用已部署页面的同源结论。

完整路径、前端请求示例和验收方法见[前后端分离页面与 SID 接入](../前端/前后端分离页面与SID接入.md)。

### 执行方式

任务路径 `:<模块名>:deployWebResources`，任务组 `AwsDevops`（部分版本 `awsdevops`）。

```bash
cd /path/to/通用脚手架/aws7

JAVA_HOME=/path/to/jdk17 \
./gradlew :<模块名>:deployWebResources --no-daemon
```

与 `deployAppJar` 的差异（选型依据）：

| 维度 | `deployAppJar` | `deployWebResources` |
|---|---|---|
| 输入 | `src/` 源码 | `web/<_appId>/` |
| 依赖任务 | `compileJava → jar` | 无编译，直接打包上传 |
| 临时产物 | `build/libs/<模块名>.jar` | `build/tmp/<模块名>.web.zip` |
| 前端改动是否需要 | 不需要 | 需要 |

判定：仅前端资源变更时执行 `deployWebResources`，不执行也不应执行 `deployAppJar`。

### 边界与排查

- 静态资源可能被平台或浏览器缓存。部署后仍返回旧内容时，先禁用缓存刷新确认，再核对目标模块目录是否正确。
- 本项目 Devops 上传 Controller 在对应目标基目录原不存在、此次创建后显式重启 App，原先存在时跳过该调用；静态资源上传也走同一入口。仍需考虑平台其他加载路径对后台任务或在途请求的影响。触发条件与资源落点见[搭建文档](从空目录搭建Gradle脚手架.md#8-第一次部署和两端交互)。
- 只上传 `web/<_appId>/`。`src/main/resources/` 等其他路径不在此任务范围内，需随 `deployAppJar` 走。
- 手动拷贝文件到平台安装目录不是等效做法，会与平台应用资源管理冲突，重新部署或升级时丢失。

## 7. 部署后的验证闭环

推荐每次按同一顺序验证：

```text
确认改动范围
  → 编译/单元测试
  → deployAppJar
  → 调用最小只读探针
  → 检查 ResponseObject
  → 检查 AWS 节点日志
  → 再执行目标业务场景
```

前端资源（`deployWebResources`）的验证链独立且更短：

```text
确认改动范围
  → deployWebResources
  → 检查 Gradle 输出中不存在 “未在[...]下找到资源文件”
  → 直接 GET 目标 URL（含缓存绕过节）
  → 确认返回的 HTML/JS 为本次产物
```

前端验证的最低判定条件是**目标 URL 返回本次构建的内容**，而不是 `BUILD SUCCESSFUL`。
上传根为空时任务同样输出成功，仅向 stderr 打印一行提示，因此必须以实际 GET 结果为准。

对于 AWS `cmd` Controller，优先使用 `/r/jd` 做 JSON 验证：

```text
GET {AWS地址}/r/jd?sid={短期会话}&cmd={命令}&requestId={关联ID}
```

验证时至少区分四层结果：

| 层次 | 判断依据 |
|---|---|
| 网络 | 端口可达、没有连接拒绝或超时 |
| 命令路由 | `cmd` 能命中目标 `@Mapping`，没有“命令不存在” |
| 响应契约 | 返回 JSON 和预期的 `ResponseObject` 结构，而不是 HTML 错误页 |
| 业务执行 | `result`、`errorCode`、数据内容及服务端日志符合预期 |

服务端异常通常只向调用方返回安全摘要，完整堆栈应从 AWS 节点日志按时间、用户、`cmd`
和 `requestId` 定位。不要为了调试把异常堆栈、SQL、SID 或敏感业务参数直接返回客户端。

## 8. “热部署”的边界

以下变更通常适合用 `deployAppJar` 做开发期快速验证：

- Controller、Service、Handler 等普通 Java 逻辑修改；
- App 自身资源文件修改；
- 不改变平台公共依赖的局部修复。

以下场景不能假定上传 JAR 后立即完全生效：

- 修改静态单例、线程、定时任务、连接池或长期缓存；
- 改变插件 Profile、监听器注册或全局扩展点；
- 新增、删除或升级第三方依赖；
- 改动与平台同名的公共类库；
- 已有请求、流程实例或后台任务仍持有旧对象；
- 平台类加载器未卸载旧版本，或集群其他节点尚未同步。

遇到这些情况，应先验证 App 停止/启动是否足够；仍有旧类时再按环境运维规范重启节点。
不要在生产环境中为了“让类生效”直接覆盖安装目录或随意删除运行时文件。

## 9. 常见问题

### Gradle 配置阶段出现陌生的版本字符串

先执行 `java -version` 和 `./gradlew --version`。如果 Gradle 跑在早期访问版或高版本 JDK，
改用 JDK 17。IDEA 能运行而终端失败时，通常是两边 Gradle JVM 不一致。

### IDEA 有任务，终端提示找不到任务

确认：

- 当前目录是脚手架根目录；
- `settings.gradle` 已 `include` 目标模块；
- 使用的是 `./gradlew`；
- 根 `build.gradle` 成功加载并应用 AWS 插件；
- 任务路径包含准确的模块名。

可先执行：

```bash
./gradlew projects
./gradlew :<模块名>:tasks --group AwsDevops
```

### 构建成功但仍运行旧代码

依次核对任务输出中的目标应用、JAR 生成时间、平台 App 状态和节点日志。确认调用请求到达的
节点就是部署目标；集群环境还要检查其他节点。必要时停止/启动 App，而不是反复上传同一 JAR。

### 出现类加载错误

检查 App JAR 是否额外包含平台已有依赖，尤其是 JSON、日志、Servlet、Spring、AWS SDK 等。
应用优先使用目标平台自带版本；确需自带依赖时必须评估类加载隔离和版本兼容。

### 上传失败或认证失败

检查部署端点是否可达、部署身份是否有效、账号是否有目标 App 权限，以及服务器时间和代理配置。
日志中不得打印密码；修复后应轮换曾暴露的凭据。

## 10. 与其他文档的关系

- 写 AWS Controller 与 `/r/jd` 请求：见 [AWS cmd请求开发.md](AWS%20cmd请求开发.md)。
- 选择扩展入口：见 [扩展点总览.md](扩展点总览.md)。
- API 与平台对象：见 [SDK与API索引.md](SDK与API索引.md)。
- App 安装、升级后的资源处理：见 [应用管理事件扩展.md](应用管理事件扩展.md)。
