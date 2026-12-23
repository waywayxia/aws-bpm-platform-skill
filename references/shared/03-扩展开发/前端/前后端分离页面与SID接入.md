# 前后端分离页面与 SID 接入

> 本文说明已经取得平台会话后如何接入前端。外部用户尚未登录平台时，先看 [6.3GA 第三方单点登录](../../04-集成与数据/单点登录.md)，通过 `/r/or`、认证插件和回调建立用户会话；不能把链接里的uid当SID使用。

AWS 平台可以托管独立前端工程的静态产物。前端通过平台入口链接取得当前用户 SID，再以 `sid + cmd` 调用后端。前端 UI 独立开发，后端继续使用 AWS Controller 和平台会话，这就是本项目采用的前后端分离方式。

本文默认平台上下文为 `/portal`，默认 App 安装在 `apps/install/<appId>/`。Web 目录同步机制由用户于 2026-11-25 确认；2026-11-26 补充本机 6.3GA 平台与 Devops JAR 的字节码核对。现有 6.3GA 应用菜单也使用 `sid=@sid` 作为动态链接参数。本次只整理文档，未重新部署前端或进行新的端到端验收。

## 1. 从应用资源到浏览器

以 `com.example.apps.demo` 为例：

| 阶段 | 路径或入口 |
|---|---|
| 本地构建产物 | `<模块>/web/com.example.apps.demo/index.html`、`assets/` |
| Gradle 部署任务 | `:com.example.apps.demo:deployWebResources` |
| 平台应用资源 | `apps/install/com.example.apps.demo/web/com.example.apps.demo/` |
| 平台同步后的 Tomcat 资源 | `webserver/webapps/portal/apps/com.example.apps.demo/` |
| 浏览器页面 | `http://localhost:8088/portal/apps/com.example.apps.demo/index.html` |

用户提到的 `deployWebResource` 在当前已核对插件中的实际任务名是 **`deployWebResources`**。资源最终复制到 Tomcat 访问目录；具体由开发态扫描或非开发态上传复制触发，见下节。Tomcat 目录不作为前端工程的权威源码目录。前端不必增加一个 Controller 来转发静态页面。

把 `dist/` 内的文件放进 `web/<appId>/`，保留 `index.html` 与 `assets/` 的相对关系。Vite 的 `base` 可以用 `./` 或实际部署前缀 `/portal/apps/<appId>/`，不能写成无关的主机根路径。嵌套页面需按实际入口调整资源路径。使用 History 路由时额外验证子路由刷新，未配置回退时优先用 Hash 路由。

### 1.1 两边文件同步的底层机制

本机 6.3GA 的实现是后台轮询文件，不是 Tomcat 自带的同步，也不是目录软链接。平台 `bin/lib/aws-infrastructure-core.jar` 中的启动链为：

```text
AWSEngine
  → ResourceScanner.start()
  → ScannerAction 后台线程
  → 等待扫描间隔后调用 WebResourceScanner.scan()
```

`ResourceScanner` 仅在 `Quota.isDEV()` 为真时注册 `WebResourceScanner`；该扫描器默认间隔为 `5000` 毫秒。线程每轮先等待，再扫描已安装应用，因而不是严格每 5 秒完成一次，也不保证部署请求返回时文件已经同步。

扫描器递归检查应用 Web 目录和 Tomcat 对应目录，使用 `File.lastModified()` 比较已有文件的修改时间，通过 Commons IO 的 `FileUtils.copyFile()`、`copyDirectory()` 执行实际复制：

| 已有对应文件的情况 | 开发态扫描行为 |
|---|---|
| 应用安装目录文件较新 | 复制到 Tomcat 目录 |
| Tomcat 目录文件较新 | 反向复制回应用安装目录 |
| 修改时间相同 | 该更新分支跳过复制，不另做内容摘要比较 |

扫描器还有目录初始化、新增、缺失与删除处理，不能把上述文件更新时间规则推广为完全对称的双向镜像；删除传播和同时编辑的结果需单独验收。仅修改浏览器可见文件，也可能被反向同步回安装目录。

非开发态要区分另一条路径。本项目 `com.raisesoft.apps.devops.jar` 的 `GradleController.deployReources` 接收 `type=web` 后写应用 Web 目录，并在 `!Quota.isDEV()` 且已确定对应的 Tomcat 目标目录（对象非空）时主动调用 `UtilFile.copyDir()`。应用安装流程另有 `CopySource2Web` 复制步骤。因此不能由“Gradle 部署后能访问”推断生产环境也持续运行开发态双向扫描器。

| 场景 | 本次确认的复制入口 |
|---|---|
| 6.3GA 开发态 | 平台 `WebResourceScanner` 持续扫描，已有文件按修改时间可双向复制 |
| 本项目 Devops 的非开发态 Web 上传 | 上传 Controller 主动从应用 Web 目录复制到 Tomcat |
| 应用安装 | 平台安装流程的 `CopySource2Web` 步骤；不等同于持续扫描 |

另外，当前上传 Controller 在**该资源类型的目标基目录原先不存在、此次创建后**调用 App restart；原先存在时跳过这个显式调用。旧说明写成“目录原已存在时重启”已更正。这里只描述此 Controller 的条件，不代表平台其他加载、监听或重启路径不存在。

### 1.2 开发与排错注意事项

- 以工程源码和构建产物为准，不同时手工修改安装目录和 Tomcat 目录，避免较新文件反向覆盖。
- 修改时间相同而内容不同可能漏更新；解压或复制保留历史时间戳也会影响选择方向。排错时对比两边时间、大小和内容摘要，再检查浏览器缓存。
- 开发态部署后允许扫描等待时间，并回读实际静态资源；不要只凭任务返回成功判断浏览器已加载新版。
- 扫描复制不是事务化整包切换。大量 JS/CSS 更新期间需考虑新旧产物混用；也不能由单机同步推断集群其他节点已更新。
- 上述行为来自本机版本字节码。7.1GA 的对应扫描器也查到了时间比较和复制分支，但本节的开发态注册条件及完整调用链以 6.3GA 为准，不外推为所有版本或部署形态的保证。

## 2. 平台链接传入当前会话

在门户菜单、按钮等支持平台公式的链接配置中填写：

```text
http://localhost:8088/portal/apps/com.example.apps.demo/index.html?sid=@sid
```

站点内链接也可用 `/portal/apps/com.example.apps.demo/index.html?sid=@sid`。`@sid` 在平台生成链接时替换，浏览器最终获得的是当前用户会话；不能把字面量 `@sid` 放进静态 HTML 并期待浏览器自行计算。如果还有其他查询参数，用 `&sid=@sid` 连接，并在生成参数时正确编码。

前端只需在入口取得 SID，调用现有 AWS 后端。缺少或失效的会话交回平台登录／入口处理，不在页面里保存平台账号口令，也不调用管理员或 MCP 的后台 SID 引导接口来替代用户会话。

### 盘点门户的企业微信入口

6.3GA 非固定资产盘点门户从企业微信 SSO 直接回到 `/portal/apps/com.awspaas.user.apps.sampleorg.assets.nonstation.inventory/index.html` 时，页面可能不带 `sid`。只检查 URL 会把已登录的用户误判为未登录。盘点门户在初始化时先取 URL 查询参数 `sid`；缺失、空白或仍是 `@sid`、`<#sid>` 时，才读取当前页面可访问的 `AWSSESSIONID` Cookie。两者都不可用时展示登录引导，不发起业务请求。服务端会话失效不触发自动换号或重放。下节为仅使用 URL 参数的通用示例。

如企业微信中仍提示登录，确认单点登录回跳后是否处于相同的浏览器上下文，以及 Cookie 的域、路径是否覆盖 `/portal/apps/` 下的入口。仅对 `/portal/r/` 生效的 Cookie 不会出现在首页的 `document.cookie` 中。`HttpOnly` Cookie 不允许脚本读取，应由平台提供受支持的会话入口，不要关闭保护或记录 Cookie 内容。

本地使用测试 Cookie 和模拟接口验证了 URL 优先、无参数、空值、未替换占位符、两处均缺失、`HttpOnly` 及路径不覆盖首页七种场景。未启动 6.3GA 平台，实际企业微信授权与回跳仍待联调。

## 3. 前端通过 `sid + cmd` 请求数据

已部署页面与 `/portal/r/jd` 同源。下面用 URL 参数读取会话，并向平台提交表单编码请求；`cmd` 和业务参数名称以目标后端的声明为准。

```javascript
const entry = new URL(window.location.href);
const sid = entry.searchParams.get('sid');
if (!sid) {
  throw new Error('请从平台入口重新打开页面');
}

// 从实际托管路径提取平台根路径，也支持代理修改 /portal 前缀的情况。
const marker = entry.pathname.indexOf('/apps/');
if (marker < 0) {
  throw new Error('无法确定平台地址，请配置 API 地址');
}
const platformRoot = entry.pathname.slice(0, marker);
const api = new URL(`${platformRoot}/r/jd`, entry.origin);

async function queryItems() {
  const response = await fetch(api, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'
    },
    body: new URLSearchParams({
      sid,
      cmd: 'com.example.apps.demo_queryItems',
      page: '1'
    })
  });
  if (!response.ok) {
    throw new Error('平台请求失败');
  }
  const result = await response.json();
  if (result.result !== 'ok') {
    throw new Error(result.msg || '请检查会话和业务权限');
  }
  return result.data;
}
```

`com.example.apps.demo_queryItems` 是示意命令，需在目标 App 通过 `@Controller` / `@Mapping` 实现。静态页面不位于 `/portal/r/` 下面，不能直接把 `./jd` 当作 API 地址，否则请求会落到 `/portal/apps/<appId>/jd`。后端仍根据受信会话识别用户并校验业务权限。详细约定见[AWS cmd 请求开发](../后端/AWS%20cmd请求开发.md)。

SID 按短期会话凭证处理：页面持有在内存中，后续请求通过 POST 携带，不记录到日志、截图或长期存储。入口链接传 SID 是本平台约定，页面避免加载会泄露完整入口 URL 的第三方资源，按项目策略设置 Referrer-Policy。用户切换页面或路由时保持必要的会话上下文，不反复重建会话。

## 4. 本地开发与平台部署的区别

前后端分离指代码和职责独立，部署后的页面仍可以与平台同源。本地使用独立端口开发服务器时，可将 API 请求代理到目标平台，前端从开发入口获得同一平台的有效 SID；本地请求地址按代理配置，不能直接套用上节的托管路径推导。没有代理而直接跨域请求时，还需要相应的跨域访问配置。

## 5. 验收顺序

1. 本地构建，确认产物位于 `web/<appId>/`，执行目标模块的 `deployWebResources`。
2. 通过 `/portal/apps/<appId>/index.html` 核对页面及 JS、CSS 加载路径，确认平台已同步到 Tomcat。
3. 从平台配置的带 `@sid` 链接打开，确认参数已替换，前端请求使用当前用户会话。
4. 发出业务 `sid + cmd` 请求，核对实际用户、业务数据与操作权限；会话失效时能返回平台入口重新登录。

部署命令细节见[Gradle 脚手架与热部署](../后端/Gradle脚手架与热部署.md)。本文聚焦前端访问和数据接通，Maven 依赖优化另见[待优化方案](../后端/从空目录搭建Gradle脚手架.md#11-待优化平台-lib-的-maven-zip-基线)。


### 部署后清理旧构建

2026-12-15 在本机 6.3GA 自动化测试应用实测。Vite 开启 `emptyOutDir`，本地构建只有当前 JS 和 CSS。安装目录及 Tomcat 目录在本轮上传前各有 31 个带哈希的旧资源。上传新版本后，两处旧文件依然存在。只清空本地输出无法处理增量部署留下的文件。

本应用采用模块内 `tools/deploy_local_web.sh`，执行 Vite 构建后运行 `deployWebResources -PpruneLocalWeb`。Gradle 在上传成功后调用同模块的 `tools/prune_web.py --apply`。只在指定的本机 6.3GA 测试应用目录使用，默认单独运行 Python 脚本只预览。该参数由本模块实现，其他项目需单独接入。

- 先按构建目录的文件清单，逐一比对安装副本、Tomcat 副本和在线响应。索引缺失、内容未同步或入口仍引用缺失文件时停止。
- 只处理该应用 `assets` 目录下名称符合 `index-` 加 8 位哈希的本应用 JS 和 CSS。保留当前构建、其他入口及递归依赖引用的文件，跳过符号链接、两端内容冲突或来源不明的文件。不要整目录删除或单独修改一侧入口。
- 工具 0.8.0 发布时共移除 62 个文件副本，合计 10,322,848 字节。0.9.0 再次发布时清理两处上一版 JS 和 CSS，共 4 个副本、636,836 字节。0.10.0 发布后再移除 4 个副本、642,202 字节。0.11.0 沿用同一 CSS，仅移除安装目录及 Tomcat 的两个旧 JS 副本，共 549,186 字节。0.12.0 发布时移除两处旧 JS 和 CSS，共 4 个副本、650,026 字节。0.13.0 更新 JS 和 CSS，移除 4 个过期副本、669,618 字节。0.14.0 两次部署分别清理 4 个旧副本，共 1,383,840 字节。0.15.0 分两次清理 4 份和 2 份旧资源，共 1,320,510 字节。0.16.0 移除两处旧 JS 和 CSS 共 4 份、730,094 字节。0.17.0 移除两处老版本 JS 和 CSS 共 4 份、733,970 字节。0.18.0 两次部署共移除 6 份过期资源、1,369,978 字节。0.19.0 两次部署共清理 8 份旧 JS 和 CSS、1,508,832 字节。0.20.0 清理 4 份旧 JS 和 CSS、758,378 字节。0.21.0 首次发布清理 4 份旧资源、763,958 字节，补充报告入口后再清理两份旧 JS、647,926 字节。两次共 1,411,884 字节，复查无残留候选。0.22.0 发布[字段映射页面](../../05-实施交付/测试与验收.md#配置跨流程字段关联)时清理 4 个旧资源副本、771,026 字节。0.23.0 两次成功发布共移除 6 个副本、1,448,818 字节。中间一次部署超时，确认安装目录和 Tomcat 入口均仍引用旧版，未提前清理。重新发布后复核 HTTP 与两处磁盘内容一致，残留候选为零。0.24.0 发布[资产自动派生录制](../../05-实施交付/测试与验收.md#资产申请的自动派生录制)和分支顺序选项，两次分别移除 4 个、2 个旧资源副本，共 1,463,892 字节。最终 HTTP 与安装目录及 Tomcat 一致，无残留候选。0.25.0 发布[派生发现配置及报告](../../05-实施交付/测试与验收.md#配置派生流程发现与总分总验收)时，两次共清理 6 个旧副本、1,490,794 字节。修正锁文件后重建，产物与部署版本一致。真实执行应避开 Web 发布窗口，见[版本变化排查](../../05-实施交付/测试与验收.md#录制未完成或时间线缺少事件)。复查两处各保留一份 JS、一份 CSS，线上与本地一致。已打开的旧页面可能需要刷新。回退时使用同一版本的入口和配套资源完整重发。该策略仅覆盖本机静态引用，不覆盖外部页面直接写死旧哈希、动态拼接地址、CDN 或集群。


## 2026-12-21 盘点门户本地部署与分发复验

本地 6.3GA 已部署当前前端，`deployWebResources` 成功，清理并备份旧资源后通过 HTTP SHA-256 逐文件校验。盘点应用 `app.distribute` 已生成 BuildNo 18 的 `.app` 包，Web 资源、后端 JAR 与模型清单均已回读。无参数入口在真实本地浏览器显示鉴权引导，隔离浏览器验证了 `sid`/`AWSSESSIONID` 的回退规则。未启动企业微信真实授权，未执行远程安装或升级。
