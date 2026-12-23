# 从空目录搭建 AWS Gradle 脚手架

本文说明如何从一个空目录搭建 AWS PaaS Java App 的 Gradle 多项目工程，并解释 `awsdevops` 任务为什么依赖平台上的 `com.raisesoft.apps.devops` 应用。

本文以 2026-11-25 对本项目应用包、Gradle 插件字节码和现有工程的核对为准。这是本项目的开发工具链，不把它描述为所有 AWS 安装环境自带的标准能力。搭建验证范围见文末。

已核对的两套基线：

| 目标平台 | JDK | Gradle | `AwsPlugin` | 平台依赖特点 |
|---|---:|---:|---:|---|
| 6.3GA | 8 | 6.9.4 | 2.5.0 | JAR 文件名通常不带平台版本号，根工程使用 `aws-libs`、`aws-ext-libs`、`aws-ext2-libs` |
| 7.x | 17 | 8.5 | 4.0.0 | JAR 文件名通常带版本号，根工程使用 `aws-libs`、`aws-ext-libs` |

6.3GA 的权威 Java 工程是 `${AWS63_PROJECT}`。`教程/bpm文档/通用脚手架/aws63` 由同步程序维护，不在副本修改 Java。`通用脚手架/aws7` 是本次平台应用包和 7.x 脚手架的取材位置。版本差异见[6.3GA 开发差异](../../../63ga/03-扩展开发/6.3GA开发差异.md)。

## 1. 先理解五层结构

一次 `deployAppJar` 实际经过下面几层：

```text
目标平台
└─ com.raisesoft.apps.devops.app
   └─ lib/com.raisesoft.apps.devops.jar
      └─ 注册平台 cmd：资源上传、开发依赖下载、应用开发辅助操作

开发机
├─ Gradle Wrapper
├─ com.raisesoft:AwsPlugin:<版本>
├─ 根工程 build.gradle / settings.gradle
├─ App 子模块 build.gradle(.kts)
└─ aws-libs / aws-ext-libs / aws-ext2-libs
```

`通用脚手架/aws7/apps/com.raisesoft.apps.devops.app` 是**平台端应用安装包**，不是 Gradle 插件。当前包的 `lib/` 中可以看到：

```text
com.raisesoft.apps.devops.jar       平台端主实现
com.raisesoft.apps.devops.jar1      同包中的另一份 JAR 文件，不作为 Gradle 插件依赖
hutool-all-5.7.11.jar
jsch-0.1.54.jar
org.eclipse.jgit-5.7.0.202003110725-r.jar
```

主 JAR 中包含 `GradleController`、`DevopsProcessor` 和资源处理类。已核对的核心入口包括：

| 入口 | 用途 |
|---|---|
| `com.raisesoft.apps.devops_deployReources` | 接收上传；应用 JAR 和依赖 ZIP 均用 `type=lib`，另支持 `web`、`page`、`common` |
| `GET/POST /r/df` 的 `groupValue=devLibs` | 由平台应用生成或返回开发依赖包 `devlibs.zip` |
| `GradleController` 的权限检查 | 根据会话校验平台超级管理员或目标 App 的管理权限 |

`deployAppJar` 的链路因此是：

```text
Gradle AwsPlugin
  → 用 localVars.gradle 中的账号登录 CONSOLE_ADMIN_LOGIN
  → 取得平台 SID
  → POST /r/jd
  → cmd=com.raisesoft.apps.devops_deployReources
  → type=lib、_appId=当前模块名、fileName=JAR 文件名、file=Base64 JAR
  → 平台 Devops Controller 解码到 apps/install/<appId>/lib/
  → 本次检查的实现：该资源类型的目标基目录原不存在、此次创建后调用 restart(appContext)
```

依赖导入的链路是：

```text
Gradle AwsPlugin 的 importAWSLibs
  → 用同一平台账号取得 SID
  → GET/下载 /r/df?groupValue=devLibs
  → repositoryName=!szdevops
  → appId=com.raisesoft.apps.devops
  → fileName=devlibs.zip
  → 解压到当前工程 aws-libs/
```

所以，只解压平台应用包中的 `lib`，不能替代 `aws-libs`。前者是平台服务端运行所需的 JAR；后者是业务 App 编译期使用的平台依赖集合。依赖包由服务端扫描运行目录的 `lib`、`jdbc` 和特定连接器应用生成，不承诺自动包含所有业务 App 的额外依赖。

也不是所有操作都调用资源上传 cmd：登录使用平台 `CONSOLE_ADMIN_LOGIN`，导入依赖使用 `/r/df`，标准 `compileJava`、`jar` 则完全在本机执行。`obscureJar` 属本地 build 分组，本次不纳入搭建主线。

### 1.1 `AwsDevops` 任务对应的本地输入

| 任务 | 本地输入 | 平台交互 |
|---|---|---|
| `deployAppJar` | `build/libs/<_appId>.jar`，任务依赖 `jar` | 资源 cmd，`type=lib` |
| `deployLibJar` | 已存在的 `build/libs/` 下文件，打成 ZIP | 同上；不会自动把所有 `runtimeClasspath` 收集到这个目录 |
| `deployWebResources` | 模块 `web/<_appId>/` 的内容 | 资源 cmd，`type=web` |
| `deployPageResources` | 模块 `template/page/` 的内容 | 资源 cmd，`type=page` |
| `deployCommonResources` | 模块 `common/` 的内容 | 资源 cmd，`type=common` |
| `importAWSLibs` | 根目录 `aws-libs/` 为下载解压目标 | `/r/df`，`fileValue=no` |
| `importAWSLibsRenew` | 同上 | `/r/df`，`fileValue=isnew`，重建归档 |

本项目两个插件版本只给没有子项目的工程注册这些任务。多项目根工程没有这一组任务，应使用完整模块任务路径。名字以 `-patch` 结尾时还有目标 App ID 截断逻辑，新建普通 App 模块不要沿用补丁命名。

## 2. 准备目录和工具

空目录搭建前准备：

1. 通过平台应用管理安装并启用 `com.raisesoft.apps.devops`。使用目标版本已验证的安装包，首次安装由有权限的管理员完成。不要只把主 JAR 拷进一个空目录来代替应用安装；应用的 manifest、插件注册、资源和依赖也要就绪。
2. 开发账号能登录平台，并有目标 App 的管理／部署权限。依赖下载另外检查账号是否属于应用开发团队；登录成功不代表可以下载或部署。
3. 选择匹配目标平台的 JDK 和 Gradle。6.3GA 必须用 JDK 8；7.x 当前脚手架使用 JDK 17。
4. 能取得对应版本的 `AwsPlugin`。当前缓存中已核对到：

```text
com.raisesoft:AwsPlugin:2.5.0   # 6.3GA
com.raisesoft:AwsPlugin:4.0.0   # 7.x
```

5. 准备一个空目录，例如：

```bash
mkdir aws-app-workspace
cd aws-app-workspace
```

需要查看本仓库安装包时，可以解压到临时目录：

```bash
unzip -l /path/to/com.raisesoft.apps.devops.app
unzip /path/to/com.raisesoft.apps.devops.app -d /path/to/temporary-inspection
jar tf /path/to/temporary-inspection/lib/com.raisesoft.apps.devops.jar
```

这些命令用于检查包内容，不是平台安装步骤。已安装应用应能注册 `GradleController` 的 cmd 和 `Plugins` 中的 `!szdevops` DC 仓库。

6. 有可用的 Gradle 命令来生成 Wrapper。如果机器没有全局 Gradle，可解压受信任的团队分发包并用其 `bin/gradle`，或复制同版本工程中的 `gradlew`、`gradlew.bat` 和 `gradle/wrapper/` 四个 Wrapper 文件。只复制属性文件或脚本不够；复制后检查分发地址和执行权限。Wrapper 生成后，后续统一使用 `./gradlew`。

先在空目录创建最小 `settings.gradle`：

```bash
printf "rootProject.name = 'aws-app-workspace'\n" > settings.gradle
```

此时先生成 Wrapper，避免尚未能下载的 `AwsPlugin` 阻塞 Wrapper 引导。Wrapper 固定 Gradle 发行版，不安装 JDK，也不提供平台 SDK。

## 3. 创建 Wrapper 和根目录

### 3.1 6.3GA

先生成或准备 Gradle 6.9.4 Wrapper：

```bash
JAVA_HOME=/path/to/jdk8 /path/to/gradle-6.9.4/bin/gradle wrapper --gradle-version 6.9.4 --distribution-type bin
```

6.3GA 的 `gradle/wrapper/gradle-wrapper.properties` 可以使用内网或本机文件分发。当前真实 6.3工程使用过本机 Gradle 分发包：

```properties
distributionUrl=file\:/path/to/gradle-6.9.4-bin.zip
```

如果团队使用可访问的 HTTPS 镜像，替换为该镜像地址。不要把不存在的本机路径提交给其他开发者。

### 3.2 7.x

```bash
JAVA_HOME=/path/to/jdk17 /path/to/gradle-8.5/bin/gradle wrapper --gradle-version 8.5 --distribution-type all
```

生成后检查：

```bash
./gradlew --version
```

显示的 Gradle JVM、Gradle 版本和操作系统都应符合目标基线。IDEA 的 Project SDK 与 Gradle JVM 是两件事，必须分别检查。

## 4. 创建根工程文件

### 4.1 `settings.gradle`

先只加入一个业务 App 子模块。`include` 的名字必须等于平台 App ID，也等于该模块目录名：

```groovy
rootProject.name = 'aws-app-workspace'
include 'com.example.apps.demo'
```

将来新增模块时再增加：

```groovy
include 'com.example.apps.demo'
include 'com.example.apps.order'
```

没有写入 `settings.gradle` 的模块不会参加 Gradle 多项目构建，也不会出现它自己的 `awsdevops` 任务。

### 4.2 `localVars.example.gradle`

用模板保存配置形状，不放真实密码：

```groovy
ext {
    // 6.3GA 示例；7.x 改成实际安装目录和 JDK 基线
    awsPaasVersion = '6.3GA'
    awsDir = '${AWS63_HOME}'
    awsEndpoint = 'http://localhost:8088/portal'
    awsUid = 'admin'
    awsPwd = '<平台登录口令>'
}
```

复制后生成本机文件：

```bash
cp localVars.example.gradle localVars.gradle
```

`localVars.gradle` 必须加入 `.gitignore`。更安全的方式是改成环境变量：

```groovy
ext {
    awsPaasVersion = System.getenv('AWS_PAAS_VERSION') ?: '6.3GA'
    awsDir = System.getenv('AWS_HOME') ?: '${AWS63_HOME}'
    awsEndpoint = System.getenv('AWS_DEPLOY_ENDPOINT') ?: 'http://localhost:8088/portal'
    awsUid = System.getenv('AWS_DEPLOY_UID') ?: 'admin'
    awsPwd = System.getenv('AWS_DEPLOY_PASSWORD') ?: ''
}
```

Gradle 插件的历史实现会把 `awsEndpoint`、`awsUid` 和 `awsPwd` 作为登录配置使用。不要把真实口令写在文档、脚本、提交记录或命令回显里。

`awsEndpoint` 是目标平台的实际上下文根。插件直接在它后面追加 `/r/jd`、`/r/df`：6.3GA本项目示例为 `http://localhost:8088/portal`，7本机与2026-12-08实测远程7.2.1.0725均使用不带`/portal`的根地址，例如 `http://bpm-test.example.invalid:8088`。不要机械补`/portal`或把`/r/jd`写进endpoint；反向代理改了上下文时，以实际可访问入口为准。远程临时覆盖配置、初始化工具集及制品回读见[7平台纯远程操作与排错](../../../7ga/mcp/7平台纯远程操作与排错.md)。

`awsPaasVersion` 和 `awsDir` 是工程辅助配置，不会自动选择插件版本、JDK 或依赖包；这些基线仍要在 Wrapper、根构建脚本和 Gradle JVM 中分别设置。只运行本地构建或 dry-run 时可不提供部署口令，真实下载和上传前才需要配置登录身份。

### 4.3 插件仓库与离线引导

`AwsPlugin` 来自本项目使用的 Maven 制品，不是平台安装包里那个同名用途的服务 JAR，也不保证在 Maven Central 能找到。正常使用团队仓库提供的插件坐标、POM 和传递依赖；仓库地址及凭据由团队配置，仓库密码不要复制到项目。

下节根脚本支持两条路径，任选其一：

- **团队 Maven**：配置 `AWS_PLUGIN_MAVEN_URL`、`AWS_PLUGIN_MAVEN_USER`、`AWS_PLUGIN_MAVEN_PASSWORD`，或事先在 `mavenLocal()` 安装完整制品。
- **经批准的本地插件包**：在根目录创建 `build-plugins/`，放 `AwsPlugin-<版本>.jar` 及它自己的运行依赖。文件依赖没有 POM，不能只复制插件 JAR。已核对需要 Jsoup、Fastjson、Commons Codec；4.0.0 的 RSA 登录还使用 Hutool Crypto。混淆任务所需的 Allatori 不属于首次部署流程。

`build-plugins/` 是 **Gradle 进程的类路径**，`aws-libs/` 是 **业务 Java 的编译类路径**。首次下载 `aws-libs` 前，前者就必须可用。本次离线验证用经检查的缓存插件及配套库组装 `build-plugins/`；这不代表新机器可自动访问原私有仓库。

### 4.4 6.3GA 根 `build.gradle`

下面是从空目录开始的最小 6.3GA 根配置。它保留了当前 6.3 工程真正依赖的关键点：AwsPlugin 2.5.0、JDK 8、三个本地 JAR 目录和模块名作为 JAR 文件名。`build-plugins/` 只有在完整备好离线插件包后才创建；空目录也会使脚本选择文件依赖分支。

```groovy
buildscript {
    repositories {
        mavenLocal()
        mavenCentral()
        if (System.getenv('AWS_PLUGIN_MAVEN_URL')) {
            maven {
                url = uri(System.getenv('AWS_PLUGIN_MAVEN_URL'))
                credentials {
                    username = System.getenv('AWS_PLUGIN_MAVEN_USER') ?: ''
                    password = System.getenv('AWS_PLUGIN_MAVEN_PASSWORD') ?: ''
                }
            }
        }
    }
    dependencies {
        if (file('build-plugins').isDirectory()) {
            classpath fileTree(dir: 'build-plugins', include: ['*.jar'])
        } else {
            classpath 'com.raisesoft:AwsPlugin:2.5.0'
        }
    }
}

plugins {
    id 'java'
    id 'idea'
}

group = 'com.actionsoft.sz'
version = '1.0'

allprojects {
    apply plugin: 'java'
    apply plugin: 'idea'
    apply plugin: 'maven-publish'
    apply plugin: 'com.raisesoft.AwsPlugin'

    apply from: "${rootProject.projectDir}/common.gradle"
    apply from: "${rootProject.projectDir}/localVars.example.gradle"

    def localVarsFile = new File(rootProject.projectDir, 'localVars.gradle')
    if (localVarsFile.exists()) {
        apply from: localVarsFile
    }

    ext._appId = project.name
    jar.archiveFileName = "${project.ext._appId}.jar"
}

subprojects {
    group = 'com.actionsoft.sz'
    sourceCompatibility = '1.8'
    targetCompatibility = '1.8'

    tasks.withType(JavaCompile) {
        options.encoding = 'UTF-8'
    }

    dependencies {
        compileOnly fileTree(
            dir: "$rootProject.projectDir/aws-libs",
            include: ['**/*.jar'])
        compileOnly fileTree(
            dir: "$rootProject.projectDir/aws-ext-libs",
            include: ['**/*.jar'])
        compileOnly fileTree(
            dir: "$rootProject.projectDir/aws-ext2-libs",
            include: ['**/*.jar'])
    }
}
```

这是收敛后的新工程模板，不是现有根脚本的逐行复制：平台库使用 `compileOnly` 防止进入运行依赖集合，保留标准 Java 目录，不带历史发布、混淆和口令配置。原有项目使用 `implementation fileTree`，其标准 `jar` 也不自动打包依赖。若测试使用平台类，应单独配置测试运行类路径。

7.x 把插件坐标改成 `AwsPlugin:4.0.0`，源码和目标版本改成 `17`，用 JDK 17 和 Gradle 8.5。使用本地插件包时也换成对应版本。按实际依赖选择是否保留 `aws-ext2-libs`，不要混用平台库。

### 4.5 `common.gradle` 与忽略规则

`common.gradle` 可以先为空文件：

```groovy
// 预留团队公共配置；不放平台账号密码。
```

当前脚手架里它主要保留历史公共构建配置，真正决定 `awsdevops` 任务的是 `AwsPlugin` 以及根工程应用的配置。

根目录 `.gitignore` 至少包括：

```gitignore
.gradle/
**/build/
localVars.gradle
aws-libs/
aws-ext-libs/
aws-ext2-libs/
build-plugins/
```

Wrapper 四个文件和不含密码的配置模板需要随工程共享。`gradle.properties` 可配置 JVM 内存、编码等，不要从历史脚手架复制仓库口令或 Token。敏感信息放环境变量或开发者私有配置。

## 5. 创建第一个 App 模块

创建与 App ID 相同的目录和最小模块文件：

```bash
mkdir -p com.example.apps.demo/src/main/java
mkdir -p com.example.apps.demo/src/main/resources
mkdir -p com.example.apps.demo/web/com.example.apps.demo
mkdir -p com.example.apps.demo/template/page
mkdir -p com.example.apps.demo/common
```

6.3GA／7.x 都可以用这个最小模块 `build.gradle`，保持 Groovy DSL，减少旧 Gradle 的额外初始化依赖：

```groovy
plugins {
    id 'java'
}

group = 'com.actionsoft.sz'
version = '1.0'
```

模块名就是 `project.name`，根脚手架会把它作为 `_appId`，并生成：

```text
com.example.apps.demo/build/libs/com.example.apps.demo.jar
```

为了先验证平台依赖可编译，在 `src/main/java/com/example/BuildProbe.java` 中写一个普通 Java 类：

```java
package com.example;

import com.actionsoft.bpms.commons.mvc.view.ResponseObject;

public final class BuildProbe {
    public String check() {
        return ResponseObject.newOkResponse().toString();
    }
}
```

这个类仅用于构建验证，不注册 cmd，也不暴露外部入口。实际 Controller 注册与访问见[AWS cmd 请求开发](AWS%20cmd请求开发.md)。先不要执行上传，先运行：

```bash
./gradlew :com.example.apps.demo:tasks --all
```

在输出里应看到 `AwsDevops` 分组及以下任务：

```text
importAWSLibs
importAWSLibsRenew
deployAppJar
deployLibJar
deployWebResources
deployPageResources
deployCommonResources
```

部分 Gradle／IDEA 版本把任务组显示成 `awsdevops`，以实际任务列表为准。`deployAppJar`、依赖导入和资源部署任务都是插件在应用阶段动态创建的；如果没有这些任务，通常是根 `build.gradle` 没有加载插件、模块没有被 `include`，或 Gradle JVM／插件版本不匹配。

## 6. 取得 `aws-libs`

### 6.1 推荐路径：使用插件从平台下载

平台端 `com.raisesoft.apps.devops` 应用的开发依赖处理器会从目标平台运行环境整理 JAR，并通过 `devLibs` 文件组提供 `devlibs.zip`。在根目录执行：

```bash
./gradlew :com.example.apps.demo:importAWSLibs --no-daemon
```

任务会以 `localVars.gradle` 的平台地址和登录账号取得 SID，调用平台的开发依赖下载入口，再解压到根目录 `aws-libs/`。6.3GA 的 `aws-libs` 应与 6.3GA 平台匹配；7.x 同理。

如果要让平台重新整理一份依赖包，才使用：

```bash
./gradlew :com.example.apps.demo:importAWSLibsRenew --no-daemon
```

`importAWSLibsRenew` 不是普通构建前的默认动作。它会要求平台重新生成依赖归档，可能耗时更长，也可能受平台端开发资源权限影响。

### 6.2 离线路径

如果目标平台不可访问，可从目标安装环境或团队制品库取得已核对的 `devlibs.zip`，把该包的 JAR 解压到 `aws-libs/`。额外应用依赖另行放入对应目录，导入任务不会自动生成下面所有目录的内容：

```text
aws-libs/
aws-ext-libs/
aws-ext2-libs/   # 仅 6.3GA 按项目实际需要保留
```

不要从 `com.raisesoft.apps.devops.app/lib/` 直接复制四个服务端 JAR 当作 `aws-libs`。应用包里的 `com.raisesoft.apps.devops.jar` 是平台端 cmd 实现，不是业务 App 编译所需的完整 SDK 依赖包。

取得依赖后先核对：

```bash
find aws-libs -name '*.jar' | wc -l
./gradlew :com.example.apps.demo:dependencies --configuration compileClasspath --offline
```

同一工程里不能混入 `6.3GA`、`6.4GA` 和 `7.x` 的平台库。JAR 文件名不带版本号时，必须结合 `awsPaasVersion`、安装目录和来源归档记录判断。

## 7. 第一次构建和任务验证

先只验证 Gradle 是否能解析根工程和任务：

```bash
./gradlew --version
./gradlew :com.example.apps.demo:tasks --all --offline
```

再编译打包：

```bash
JAVA_HOME=/path/to/target-jdk ./gradlew :com.example.apps.demo:clean :com.example.apps.demo:jar --offline --no-daemon
```

验证 JAR 名称和内容：

```bash
ls -lh com.example.apps.demo/build/libs/com.example.apps.demo.jar
jar tf com.example.apps.demo/build/libs/com.example.apps.demo.jar | sed -n '1,80p'
```

注意：平台库在本模板中使用 `compileOnly`。不要通过 `zipTree(configurations...)` 把整套 `aws-libs` 打进 App JAR，平台运行时已经提供这些类。业务自有第三方依赖需单独审核和部署，标准 `jar` 不会自动包含它们。

最后做一次不上传的任务链检查：

```bash
./gradlew :com.example.apps.demo:deployAppJar --dry-run --no-daemon
```

看到目标模块的 `jar` 和 `deployAppJar` 任务，才能继续实际部署。`--dry-run` 只能检查 Gradle 任务链，不能验证平台账号、权限、cmd 入口或目标 App 是否存在。

## 8. 第一次部署和两端交互

确认以下条件后再上传：

- `localVars.gradle` 指向正确目标平台；
- `awsUid` 对目标 App 有开发／部署权限；
- 目标平台已安装并启用 `com.raisesoft.apps.devops`；
- `com.example.apps.demo` 已在平台建好并安装，账号有管理权限；资源上传不负责新建平台 App、生成 manifest 或创建 BO／表单／流程模型；
- 构建产物是当前模块的 `build/libs/<模块名>.jar`。

执行：

```bash
JAVA_HOME=/path/to/target-jdk ./gradlew :com.example.apps.demo:deployAppJar --no-daemon
```

插件会登录 `/r/jd`，发送 `CONSOLE_ADMIN_LOGIN`，取得 SID 后调用：

```text
cmd=com.raisesoft.apps.devops_deployReources
_appId=com.example.apps.demo
type=lib
fileName=com.example.apps.demo.jar
file=<Base64 编码的 JAR>
```

本次检查的资源 Controller 写入基目录如下，路径相对平台运行工作目录：

```text
lib    → ../apps/install/<appId>/lib/
web    → ../apps/install/<appId>/web/
page   → ../apps/install/<appId>/template/
common → ../apps/install/<appId>/
```

这是当前安装包的**真实写入基目录**。插件的目录压缩保留最外层目录，因此最终资源位置还要加上 ZIP 条目中的这一层：

| 任务输入 | ZIP 条目示例 | 解压后相对 App 安装目录的位置 |
|---|---|---|
| `web/com.example.apps.demo/index.html` | `com.example.apps.demo/index.html` | `web/com.example.apps.demo/index.html` |
| `template/page/example.htm` | `page/example.htm` | `template/page/example.htm` |
| `common/example.json` | `common/example.json` | `common/example.json` |

所以平台基目录和最终资源目录不是同一个层级。第一次使用前核对 ZIP 条目和原有同类资源，避免多套一层目录。平台会把 `apps/install/<appId>/web/<appId>/` 下的内容同步到 `webserver/webapps/portal/apps/<appId>/`，默认访问 `/portal/apps/<appId>/`。链接由平台动态附加 `sid=@sid` 后，独立前端页面可用 `sid + cmd` 调用后端，详见[前后端分离页面与 SID 接入](../前端/前后端分离页面与SID接入.md)。

2026-11-26 复核更正：本次服务端实现会在该资源类型的目标基目录**原先不存在、此次创建后**调用 App restart；原先存在时跳过此 Controller 的显式重启。普通 JAR 部署对应 `lib`，其他资源对应上表各自基目录。不能据此排除平台其他加载路径的影响；有后台任务或在途请求时仍应先评估。

Web 文件同步也分两条路径：6.3GA 开发态由平台后台扫描器按修改时间复制，Tomcat 中较新的文件可以反向同步；本项目非开发态 Web 上传由 Controller 主动复制。具体机制和排错见[两边文件同步的底层机制](../前端/前后端分离页面与SID接入.md#11-两边文件同步的底层机制)。

部署返回成功后，还要用平台实际行为验证：

1. JAR 中新增类或方法能被目标 App 加载；
2. Controller 的 cmd 能返回预期结果；
3. App 重载后旧类和缓存没有继续生效；
4. 目标 App 的 `lib` 里没有被错误上传业务依赖或重复平台 JAR；
5. 前端资源变更使用对应的 `deployWebResources`、`deployPageResources` 或 `deployCommonResources`，不要用 `deployAppJar` 代替。

`deployAppJar` 是开发期快速部署，不是生产发布系统。生产环境应使用可审计、可回滚的制品发布流程，且不要把 SID、密码或真实平台路径写入日志和提交记录。

## 9. 从空目录排错

| 现象 | 首先检查 |
|---|---|
| 没有 `AwsDevops` 任务组 | 根工程是否 `apply plugin: 'com.raisesoft.AwsPlugin'`；插件版本是否已解析；模块是否被 `include` |
| 配置阶段报陌生版本或插件错误 | JDK、Gradle、`AwsPlugin` 是否匹配 6.3GA／7.x；6.3GA 用 JDK 8 + 2.5.0，7.x 用 JDK 17 + 4.0.0 |
| `importAWSLibs` 下载失败 | 平台是否安装 `com.raisesoft.apps.devops`；账号是否有开发资源权限；`awsEndpoint` 是否与目标平台实际上下文一致（7本次根上下文不带`/portal`）；目标平台是否能访问 `/r/df` |
| `deployAppJar` 登录失败 | `localVars.gradle` 的账号和口令、RSA 登录入口、平台时区参数和 `/r/jd` 是否正确；不要把口令打进命令行或日志 |
| 上传返回无权操作此应用 | 当前账号不是平台管理员，也不在目标 App 的开发团队；检查目标 App ID 与模块目录名是否一致 |
| 上传成功但代码不生效 | 查看目标 App 的 `lib`、确认 JAR 文件名；按平台版本验证 App 重载／重启和缓存；集群节点要逐一确认 |
| 编译找不到 `com.actionsoft.*` | `aws-libs` 未下载、目录为空、依赖版本错或 Gradle 离线缓存没有对应 JAR |
| 第一次下载前报 `NoClassDefFoundError` | 缺的是 Gradle 插件自身依赖还是业务编译依赖；使用文件类路径时检查 `build-plugins` 的 Jsoup、Fastjson、Codec、Hutool 等，不要拿平台应用 JAR 替代插件 |
| 平台资源部署后被升级覆盖 | 不要手动写 `apps/install`；使用应用资源和正式发布包管理资源 |

`AwsPlugin` 的部分动作在异常时只打印错误，或在没有输入文件时直接返回。因此 `BUILD SUCCESSFUL`、任务执行完、甚至一行“部署成功”都不足以验收；还要核对平台响应、真实 JAR 和业务请求。本次包的上传入口与历史插件中还存在宽松的文件／ZIP、TLS 校验处理，不能把它作为未经安全加固的公网生产上传服务。

登录行为也有版本差异：已核对的 2.5.0 使用平台用户名和口令登录，没有 4.0.0 的 RSA 重试分支；4.0.0 遇特定“密码解密错误”响应时再用 RSA 编码重试。不能把它们等同于 MCP 的 `SSOUtil`／HMAC SID 引导。搭建本地可编译工程不代表部署登录已通过，目标环境要求的密码策略需单独验收。历史插件还包含宽松的 HTTPS 校验，不应把换成 HTTPS 当成已经完成安全加固。

## 10. 本次取证与验证边界

取证对象包括本仓库的 `.app` 包、其主 JAR、Gradle 缓存中的 `AwsPlugin` 2.5.0／4.0.0，以及本机 6.3GA 与 7.x 工程。包内主 JAR 与本机两个平台安装目录中的主 JAR 的 SHA-256 一致。`.jar1` 文件与主 JAR 内容不同，本次不把它当作活动实现。

方法包括：用 ZIP 读取包目录和 `manifest.xml`，用 `javap -v/-c` 核对 Controller 的 `@Mapping`、入参、鉴权、上传落点、重启逻辑，以及插件创建任务和 HTTP 调用的路径。源码 JAR 只作为 2.5.0 的补充材料，4.0.0 以字节码为准。

验证阶段在独立临时目录创建根工程和 `com.example.apps.demo`，分别使用两套 JDK／Gradle／插件，检查任务列表、编译引用平台 `ResponseObject` 的最小 Java 类、标准 JAR 名与内容和 `deployAppJar --dry-run`。本次不上传测试 JAR、不安装或重启任何 App，也不重建平台依赖包；服务端行为为代码取证，不冒充端到端部署验收。

## 11. 待优化：平台 lib 的 Maven ZIP 基线

状态：待优化，仅记录方案，不属于本次实施范围。平台 `bin/lib` 中有约 200 多 MB 的依赖，暂不要求先裁剪或划分核心库。

过渡方案是把目标平台的完整 lib 快照作为有固定版本的 ZIP 制品发布到私有 Maven 仓库；Gradle 按基线下载，解压到本机受忽略的依赖目录，再加入编译类路径。基线记录平台及补丁信息、原相对路径、文件大小和 SHA-256，同一正式版本不覆盖。它减少各工程手工拷贝和版本混用，依赖仍会下载并保存在本地缓存；切换基线时还需核对目标运行平台。

后续再评估逐 JAR 发布和全量依赖集合。本次不修改插件、依赖下载、平台部署接口或已有工程的 lib。

## 12. 与现有文档的关系

- 已有工程如何部署和热更新：见[Gradle 脚手架与热部署](Gradle脚手架与热部署.md)。
- 6.3GA 与 7.x 的 JDK、插件和依赖差异：见[6.3GA 开发差异](../../../63ga/03-扩展开发/6.3GA开发差异.md)。
- 平台端 `com.raisesoft.apps.devops` 的安装包来源：`通用脚手架/aws7/apps/com.raisesoft.apps.devops.app`。
- Java 扩展入口和部署后的验证：见[扩展点总览](扩展点总览.md)及对应后端扩展专题。
