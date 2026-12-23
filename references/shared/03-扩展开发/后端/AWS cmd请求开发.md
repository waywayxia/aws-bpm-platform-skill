# AWS `cmd` 请求开发

> [7.1GA 跨应用事务作用域共享](./事务与异常.md#14-跨应用事务作用域共享)：`innerRun` 内层不继承外层 `getParam` 对象。实测 `setParam(key,null)` 不能清除，跨分派票据改用请求属性并显式移除。

> [7.1GA 同步回滚标记](./事务与异常.md#13-同步回滚标记)：原生命令返回成功时，外层可在提交前检查本次同步事件的失败标记。

> [7.1GA 原生页面办理与 CMD 监听](./事务与异常.md#12-原生页面办理与-cmd-监听)实测：业务拒绝走 AFTER 且返回 error，独立 CMD 未捕获异常走 ERROR。不可单看事件编号判断成功。

> 7平台审计页和cmd监听另行核对见[7合规扩展](../../mcp/7平台合规扩展与可选观测.md#4-cmd监听在7的真实能力和边界)。CMD_EXEC_AFTER是void回调，不可仅凭存在常量就假定替换args中的字符串能改掉原响应；未授权时不部署全局安全拦截。

AWS `cmd` 请求机制是平台自有的 Web 命令分派框架。App 页面与平台后端进行数据交互时，通常通过 `cmd` 请求进入平台分派器，再由 AWS Controller 调用 View、BO/DAO、CC 或 Dataflow 完成处理。

官方菜单将本模块命名为“Spring MVC for AWS 编程”，但它只使用了少量相似概念，并不具备大部分 Spring MVC 特性。本文使用“AWS `cmd` 请求”这一名称，避免 Agent 错误套用 Spring 的依赖注入、过滤器、拦截器、参数解析、异常处理、`@RequestMapping`、`@RestController` 或其他运行机制。只使用本文和目标版本平台依赖明确提供的 AWS 类与注解。

## 1. 适用范围与选型

| 需求 | 优先入口 |
|---|---|
| App 页面打开 HTML | `./w` + AWS MVC Controller + `ActionWeb` |
| App 页面读取或提交 JSON | `./jd` + AWS MVC Controller + `ResponseObject` |
| App 页面上传/下载文件 | `./uf` / `DCContext.getDownloadURL()` + DC 文件处理器 |
| 同一平台内 App 间调用 | ASLP，见[自定义服务接口](./自定义服务接口.md) |
| 外部系统调用标准开放接口 | API 发布、REST/Web API 或受控 ASLP HTTP 服务 |
| 访问流程、任务、BO、组织等平台数据 | Controller 后调用 Java SDK，见[SDK 与 API 索引](./SDK与API索引.md) |

普通 AWS `cmd` Controller 不是插件 Profile，不通过 `PluginListener` 注册。控制器随 App 的后端 JAR 部署，普通查询参数和表单参数可直接绑定，大多数 `cmd` 不需要 `action*.xml`。只有需要对特殊来源的参数做显式声明时才配置该文件，最常见的是 POST 请求以原始 `body` 传递 JSON、XML 等内容。

这里所说的是普通 Controller。若要在 Controller 之前全局监听并改写平台 `cmd`，则需要额外注册 `DispatchEventPluginProfile`，见 [4.1 全局拦截与改写 `cmd`](#41-全局拦截与改写-cmd)。

## 2. 请求处理链

```text
浏览器 / App 页面
    │  ./w、./jd、./xd、./uf、./df + sid + cmd
    ▼
平台 `cmd` 请求分派器
    ▼
AWS 代理控制器
    │  普通参数直接绑定
    │  如配置 action*.xml，则按声明提取 body 等特殊参数
    │  按 @Mapping(cmd) 定位方法并绑定参数
    ▼
应用 Controller
    ▼
ActionWeb / Service
    ├─ BO / Java SDK
    ├─ ModelBean / DaoObject / DBSql
    ├─ Cache
    ├─ CC API
    └─ DataflowAPI
    ▼
HTML 或 ResponseObject(JSON/XML)
```

框架负责前端请求接收、命令路由、参数绑定和按请求类型组装响应；业务参数校验、记录级权限、事务设计、幂等和外部调用失败处理仍由应用负责。

## 3. 后端控制器

### 3.1 AWS 注解

必须导入 AWS 的注解：

```java
import com.actionsoft.bpms.server.bind.annotation.Controller;
import com.actionsoft.bpms.server.bind.annotation.Mapping;
```

| 注解 | 作用 |
|---|---|
| `@Controller` | 声明一个 AWS 后端处理控制器类 |
| `@Mapping("cmd")` | 把方法绑定到指定请求命令 |

`@Controller` 不是 Spring 原生的 `org.springframework.stereotype.Controller`。同一 `cmd` 不应重复映射；命令建议采用“App ID + 下划线 + 动作名”，区分大小写，例如 `com.example.order_queryOrders`。

### 3.2 最小控制器

```java
package com.example.order.controller;

import com.actionsoft.bpms.server.RequestParams;
import com.actionsoft.bpms.server.UserContext;
import com.actionsoft.bpms.server.bind.annotation.Controller;
import com.actionsoft.bpms.server.bind.annotation.Mapping;
import com.example.order.web.OrderView;

@Controller
public class OrderController {

    @Mapping("com.example.order_queryOrders")
    public String queryOrders(UserContext me, RequestParams params) {
        return new OrderView(me).queryOrders(params);
    }
}
```

官方推荐 Controller 只负责拦截、绑定和分派。示例把具体处理交给继承 `ActionWeb` 的 View；复杂业务可再由 View 调用独立 Service/DAO，避免把 SQL、外部请求和大段业务规则堆在 Controller 中。

### 3.3 可绑定参数

控制器方法可以声明以下参数：

| 参数 | 含义 |
|---|---|
| `UserContext` | 当前操作者及会话上下文 |
| `RequestParams` | 按参数名动态读取请求值 |
| 名为 `clientIp` 的 `String` | 客户端 IP |
| 名为 `responseType` 的 `String` | 请求结果类型，如 `W`、`JD`、`XD` |
| 与请求参数同名的变量 | 支持 `String`、`Integer`、`Boolean`、`Long`、`Double` |

两种接参方式：

```java
@Mapping("com.example.order_save")
public String save(UserContext me, String orderId, Integer quantity) {
    // 变量名必须与请求参数名一致；只有使用 action.xml 时还要与其声明一致。
    return new OrderView(me).save(orderId, quantity);
}

@Mapping("com.example.order_save")
public String save(UserContext me, RequestParams params) {
    String orderId = params.get("orderId");
    String quantity = params.get("quantity");
    return new OrderView(me).save(orderId, quantity);
}
```

显式参数便于阅读和重构；`RequestParams` 更灵活，但取出的值通常仍需自行完成空值、类型、范围和格式校验。不要只依赖前端校验。

## 4. 按需使用 `action*.xml`

`action*.xml` 不是开发 `cmd` 的必需文件。大部分普通 GET、POST 表单或查询参数请求只需让前端参数名与 Controller 参数或 `RequestParams` 读取名称一致，不配置任何 `action*.xml`。

最常见的配置场景是：当前 `cmd` 使用 POST，请求内容是 JSON、XML 等原始请求体，需要通过 `type="body"` 把整个 body 绑定到一个参数。此时建立 UTF-8 无 BOM 的 `action*.xml`；文件名以 `action` 开头、以 `.xml` 结尾，同一 App 可以有多个这类文件。

```xml
<?xml version="1.0" encoding="utf-8"?>
<aws-actions>
    <cmd-bean name="com.example.order_importJson">
        <param name="sid" />
        <param name="payload" type="body" />
    </cmd-bean>
</aws-actions>
```

只在配置该文件时，`cmd-bean/@name`、`@Mapping` 的值和前端 `cmd` 才需要三处完全一致。`param` 用于声明框架应从何处提取参数：

| `param/@type` | 值来源 |
|---|---|
| 不设置 | URL 查询参数或 `application/x-www-form-urlencoded` 请求体 |
| `body` | `application/json`、`application/xml` 等原始请求体，控制器接收字符串 |
| `cookie` | 同名 Cookie |
| `header` | 同名 HTTP Header |

表中列出了平台支持的参数来源，但常规开发不要为了普通 URL 或表单参数额外创建 `action*.xml`。Agent 只有在明确看到原始 body、Cookie、Header 等特殊绑定需求，或现有应用已经使用该文件时才添加配置。

> **版本与实测（2026-11-02，6.3GA 运行实例 + 两侧 JAR 反编译）。**
> 这四种来源在 6.3 与 7.1 中**实现一致**：6.3 在 `com.actionsoft.webframework.util.ParameterHelper`（`javax.servlet`），
> 7.1 在 `com.actionsoft.springboot.util.ParameterHelper`（`jakarta.servlet`），`header` 分支都直接调用
> `HttpServletRequest.getHeader(name)`。实测要点：
>
> - **不声明就不读。** 没有在 `action*.xml` 里写 `type="header"` 的 cmd，平台不会去看任何请求头。
>   把 `cmd`、`sid`、`taskInstId` 全部放进 Header 再调用平台自带的 `CLIENT_BPM_FORM_MAIN_PAGE_OPEN`，
>   返回的是“请求无效，CMD参数未提供”。
> - **`type` 属性值精确匹配。** 反编译可见分支用 `String.equals` 比较，写 `Header`、`HEADER` 不生效。
> - **Header 名称大小写不敏感。** 由 Servlet 容器按规范处理，`X-Token` 与 `x-token` 等价；
>   这一点与 query/body 参数名不同。
> - **query / 表单体参数名大小写敏感。** `CMD`、`SID` 大写会直接返回错误页；
>   `openstate` 这类业务参数被丢弃时**不报错**，表单照常渲染但取到默认值。排错时先核对参数名拼写与大小写。
>
> 另外，缺少 `taskInstId` 时 `CLIENT_BPM_FORM_MAIN_PAGE_OPEN` 不会报错，而是**降级为只读渲染**，
> 现象是页面能打开但没有“作废/转办”等任务按钮。


不要把客户端传入的 Header、Cookie、`clientIp` 或 `sid` 当成业务授权结论。身份由平台会话识别后，仍需检查当前用户是否有权操作目标业务对象。

### 4.1 全局拦截与改写 `cmd`

只需观察执行结果时，先看 6.3.GA.0808 [独立录制实测](./流程全局事件监听器.md#测试工具独立录制)。该环境下，原生表单保存触发 `CMD_EXEC_AFTER`，回调参数依次为 `Exchange`、`AppCmd` 和本次结果。本次实测返回字符串，工具只判断成功状态并按选定实例回读 BO，未改写参数、重发命令或保存完整响应。其他命令和平台版本需分别验证。

> 本节来自项目实测。`DispatchEventPluginProfile`、`ServerEventListener`、`Exchange`、`Events` 和 `DispatcherRequest` 属于平台调度机制，类所在包、方法签名及事件编号必须在目标平台依赖中编译和验证。
>
> **适用边界**：下方代码演示可选增强，不是强制合规/权限策略的可直接上线模板。“失败开放”与可由客户端提交的递归标记不能作为强制安全边界。产品审计页改造另见 [产品页面与 cmd 合规扩展](../../08-审计合规/产品页面与cmd合规扩展.md)，尤其是服务端筛选、导出和失败策略。样例涉及内部调度细节；类存在或签名通过不代表受支持的公开契约，启用前遵守 [平台命令拦截红线](../../06-运维排错/反模式红线.md#152-平台级安全算法匿名能力和命令拦截)，不能据此自动部署。

> 2026-12-08补充：下方参数重试标记是原项目机制说明。新建7平台补丁时，继续监听、逐修复去重和响应修复链按[§4.2 多应用监听与响应修复链](#42-多应用监听与响应修复链7平台实测)执行；不要只复制参数标记样例就认为已覆盖跨应用串联。

平台允许在请求分派阶段监听 `cmd`。常见用途是统一改造平台通用功能，或在不修改平台代码的前提下绕开、修复特定版本的问题。基本链路如下：

```text
原始 cmd
    ↓ DispatchEventPluginProfile / ServerEventListener
改写为自定义 cmd，并保存原 cmd
    ↓
自定义 @Mapping Controller
    ├─ 调用原 cmd 前加工参数
    ├─ 重新分派并执行原 cmd
    └─ 调用原 cmd 后加工响应
```

#### 注册拦截器

在所属 App 唯一的 `PluginListener.register(...)` 中加入：

```java
profiles.add(new DispatchEventPluginProfile(
    ImproveFilter.class.getName(),
    "BPM-CMD优化"
));
```

第一个参数是实现 `ServerEventListener` 的拦截器类名，第二个参数用于描述拦截器用途。普通 `@Controller` 仍不需要注册；这里注册的是位于 Controller 之前的全局调度监听器。

#### 判断并改写请求

`Exchange` 是平台请求调度中的交换对象，可读取当前 `cmd`、参数及请求相关信息。调用 `exchange.setCmd(...)` 后，本次请求将转向新的命令：

```java
public final class ImproveFilter implements ServerEventListener {

    private static final String SOURCE_CMD =
        "CLIENT_BPM_WORKLIST_PROCESSINST_CREATE_AJAX";
    private static final String TARGET_CMD =
        "com.awspaas.user.app.bpmimprove.processcreateajax";
    private static final String PRE_CMD = "pre_cmd";
    private static final String RETRY_FLAG = "improve_retry_flag";

    @Override
    public void dispatchEvent(int event, Object... args) {
        Exchange exchange = null;
        Map<String, String> params = null;
        String incomingCmd = null;
        try {
            if (event != 1 || args == null || args.length == 0
                    || !(args[0] instanceof Exchange)) {
                return;
            }

            exchange = (Exchange) args[0];
            incomingCmd = exchange.getCmd();
            params = exchange.getParameters();
            if (params == null || "1".equals(params.get(RETRY_FLAG))) {
                return;
            }

            if (SOURCE_CMD.equals(incomingCmd)) {
                params.put(PRE_CMD, SOURCE_CMD);
                params.put(RETRY_FLAG, "1");
                exchange.setCmd(TARGET_CMD);
            }
        } catch (Throwable error) {
            // 增强逻辑失败时恢复原请求，让平台继续执行原 cmd。
            if (exchange != null && incomingCmd != null) {
                exchange.setCmd(incomingCmd);
            }
            if (params != null && SOURCE_CMD.equals(incomingCmd)) {
                params.remove(PRE_CMD);
                params.remove(RETRY_FLAG);
            }
            System.err.println("[CMD代理] 改写 cmd 失败，保留原 cmd=" + incomingCmd);
            error.printStackTrace();
        }
    }
}
```

项目实测中 `event == 1` 表示该请求分派事件。不要据此猜测其他事件编号的含义。`improve_retry_flag` 是必要的递归保护：自定义 Controller 重新分派原命令时还会触发监听器，没有该标记就可能在原命令和代理命令之间循环。

使用 `SOURCE_CMD.equals(exchange.getCmd())`，避免当前 `cmd` 为空时由 `cmd.equals(...)` 引发空指针。拦截条件还应尽量精确；不要用前缀或模糊匹配批量改写无关平台命令。拦截器属于附加增强层，捕获到异常后必须恢复原 `cmd`，不能因为增强失败阻断平台原功能。

#### 在自定义 Controller 中调用原 `cmd`

自定义命令正常使用 AWS `@Mapping` 承接。事前改造先调整参数再执行原命令；事后改造在取得原始结果后再按响应类型处理：

```java
@Mapping("com.awspaas.user.app.bpmimprove.processcreateajax")
public String processCreateAjax(UserContext me, RequestParams params) throws Throwable {
    final String originalCmd = "CLIENT_BPM_WORKLIST_PROCESSINST_CREATE_AJAX";
    Map<String, String> originalParams;
    try {
        originalParams = params.asMap();
    } catch (Throwable error) {
        // 参数读取也属于增强逻辑；失败时仍尝试调用固定的原 cmd。
        logCmdError("读取请求参数", originalCmd, error);
        originalParams = new HashMap<>();
    }
    Map<String, String> forwarded = new HashMap<>(originalParams);

    try {
        // pre_cmd 只做一致性检查；真正执行的命令始终使用服务端常量。
        if (!originalCmd.equals(params.get("pre_cmd"))) {
            logCmdError(
                "原始 cmd 校验",
                originalCmd,
                new IllegalArgumentException("pre_cmd 与预期不一致")
            );
        }

        String processDefId = params.get("processDefId");
        if (processDefId != null && processDefId.contains("###")) {
            String[] pair = processDefId.split("###", 2);
            forwarded.put("title", pair[0]);
            forwarded.put("processDefId", pair[1]);
        }
    } catch (Throwable error) {
        // 事前加工失败时放弃加工，使用原始参数继续执行原 cmd。
        logCmdError("事前参数加工", originalCmd, error);
        forwarded = originalParams;
    }

    String result = goToCmd(originalCmd, me, forwarded);

    try {
        // 按实际响应类型解析并渲染；renderResult 为项目自己的事后处理。
        return renderResult(result);
    } catch (Throwable error) {
        // 事后渲染失败时直接返回原 cmd 的原始结果。
        logCmdError("事后结果渲染", originalCmd, error);
        return result;
    }
}
```

调用原命令的项目实测写法：

```java
public String goToCmd(
        String cmd,
        UserContext me,
        Map<String, String> params) throws Throwable {

    Exchange exchange;
    try {
        exchange = DispatcherRequest.getContext().getExchange();
        exchange.setCmd(cmd);
        exchange.setParameters(params);

        // 重新进入请求分派事件，使平台的其他调度/安全处理仍有机会执行。
        try {
            Events.dispatchEvent(1, new Object[] { exchange });
        } catch (Throwable error) {
            // 其他监听器异常时恢复本次要执行的原 cmd 和原始参数。
            logCmdError("重新触发调度事件", cmd, error);
            exchange.setCmd(cmd);
            exchange.setParameters(params);
        }
    } catch (Throwable error) {
        logCmdError("准备执行原始 cmd", cmd, error);
        // 代理准备失败时直接执行固定的原 cmd；其自身异常不在这里捕获。
        return fireCmd(cmd, me, params);
    }

    // 放在增强逻辑的 catch 外，原 cmd 自身异常由平台原有机制处理。
    return fireCmd(exchange.getCmd(), me, exchange.getParameters());
}

public String fireCmd(
        String cmd,
        UserContext me,
        Map<String, String> params) throws Throwable {

    Exchange exchange = new Exchange();
    exchange.setCmd(cmd);
    exchange.setParameters(params);
    exchange.setClientIp(params.get("clientIp"));
    exchange.setSid(me.getSessionId());

    return DispatcherRequest.fireCmd(
        exchange,
        me,
        cmd,
        exchange.getResponseType()
    );
}

private void logCmdError(String stage, String cmd, Throwable error) {
    // 实际项目优先替换为统一日志组件，并避免输出 sid、密码和敏感参数。
    System.err.println("[CMD代理] " + stage + "失败，cmd=" + cmd);
    error.printStackTrace();
}
```

`Events.dispatchEvent(1, ...)` 会再次经过调度监听链，随后 `DispatcherRequest.fireCmd(...)` 执行最终命令。监听器可能继续修改 `exchange.getCmd()` 或参数，因此调用 `fireCmd` 时应使用重新分派后的值，而不是重新使用旧变量。

#### 使用边界

- `pre_cmd`不能决定任意转发目标。恢复原生命令时使用服务端固定源命令或白名单；重新经过其他应用的监听后，应执行**监听链最终改写的cmd和参数**，不要再强行覆盖回原cmd。原始入口、身份和权限校验仍需保留。
- 自定义 `cmd` 与 `@Mapping` 必须一致。只有该命令确实使用 `action*.xml`（例如 POST 原始 body）时，才同步维护 `cmd-bean` 和相应参数声明；拦截器在服务端写入的 `pre_cmd`、递归标记不因此要求新增 XML。
- 保留递归标记，且只拦截原命令。代理命令不得再次被同一规则改写。
- 原命令的身份、权限和业务校验不能被代理层跳过。`sid`、用户、客户端 IP 及必要请求属性应来自可信的当前请求。
- 事后处理 JSON、XML 或 HTML 时，应先按真实响应类型解析；避免用字符串替换破坏响应协议、编码或转义。
- **本节可选增强样例**采用“失败开放”：拦截器失败就保留原请求，事前加工失败就用原参数，事后加工失败就返回原结果。仅当回原路径不会违反强制要求时适用；强制合规/权限过滤不允许静默回未增强或未过滤结果，应按批准策略限制受影响入口并告警，不能照搬此兜底。
- “失败开放”不包含原 `cmd` 自身。`DispatcherRequest.fireCmd(...)` 不包在兜底 `catch` 中；原命令本来存在的异常继续抛出，由平台原有异常机制处理，避免代理层掩盖真实故障。
- 该方式依赖平台内部命令及调度行为。平台升级后原 `cmd`、参数、响应结构或监听顺序可能变化，必须做回归测试；能通过公开 Controller、事件或 SDK 完成的需求，优先使用公开能力。
- 日志至少记录增强处理的阶段和 `cmd`，实际项目优先使用统一日志组件。不得记录 Session、密码或完整敏感参数；不要在代理层重复记录并吞掉原 `cmd` 自身的异常。

### 4.2 多应用监听与响应修复链（7平台实测）

授权类改造不能照搬可选显示补丁的失败开放策略。7 平台“按流程创建部门委托”的[独立应用与 CMD 监听边界](../../02-流程引擎/流转控制.md#独立应用与-cmd-监听的修复边界)已定位列表、表单访问/只读、代理意见的多层判断：拦截列表不等于替换内部委托谓词，修复尚未部署。

本节记录2026-12-08在远程 **7.2.1.0725 / Java17.0.15** 的实际方案，应用为“7平台优化”`com.awspaas.user.apps.fix.aws7`。它修复原生表单JSON中旧数值组件缺少format的问题；同一机制适用于按明确版本、命令和结构核实的其他可选兼容修复。不能直接把本次结论推广为所有7.x命令的稳定扩展契约。

#### 两条规则分别保证

1. **同一HTTP请求中，同一个修复最多尝试一次**。重复的是A修复时，只跳过A，B/C及其他应用的修复仍可继续。
2. **本应用处理完，不能截断平台监听链**。后续应用仍可识别原命令、改参数、转入自己的Controller并加工响应；不能把“防本应用递归”实现为“跳过所有监听”。

平台可能多次通知同一个`dispatchEvent`方法；这里保证接管和修复逻辑不重复，不承诺平台只调用Java回调一次。浏览器重新发送的另一个HTTP请求属于新请求，不是本规则要去重的同一请求。

#### 先继续监听，再执行最终命令

用户提供的`Improve7Filter`与`Improve7Contoller.goToCmd`采用以下模式：Filter设置自己的重试标记并改写cmd，Controller恢复原命令与参数，再调用：

```java
Events.dispatchEvent(ServerEventListener.CMD_ACCEPT, exchange);
// 其他应用可能已将其改写为自己的代理命令；必须使用此刻的值。
return fireCmd(exchange.getCmd(), me, exchange.getParameters());
```

不要在Events执行后又调用固定旧cmd，否则其他应用虽收到回调，其改写结果却被丢弃。也不要清空其他应用的重试标记、共享pre_cmd或覆盖它们的参数；只维护自己的命名空间。

“7平台优化”把这部分封装为[NativeCommandContinuation](../../通用脚手架/aws7/com.awspaas.user.apps.fix.aws7/src/main/java/com/awspaas/user/apps/fix/aws7/service/NativeCommandContinuation.java)，采用完整`DispatcherRequest.innerRun`。本版本innerRun内部已经广播CMD_ACCEPT，再解析监听链最终cmd并执行会话/访问检查。因此**不要同时在外面手工再广播一次Events**，否则同一阶段会通知两次。源命令固定、用户/SID/HTTP上下文保留，不通过直接调用原Controller绕过原生入口检查。

跨应用执行和返回顺序是两件事：

```text
进入：原请求 → A监听/Controller → 继续监听 → B监听/Controller → 原生命令
返回：原生响应 → B的响应修复 → A的响应修复 → 浏览器
```

应用内多个修复按显式注册列表执行；跨应用响应修复按代理调用栈回退。平台注册顺序可能因应用停启而改变，不能靠“我的应用总在最后”保证效果。

#### 按修复ID去重，不用全局“已处理”标志

标记存入**服务端HTTP request attribute**，键由本应用ID与稳定修复ID组成，例如`fix.<appId>.numeric-format-defaults`。完整attribute还带守卫自己的固定前缀。相同请求下使用同步原子占位，首次放行，重复则只跳过此修复。标记保留到请求结束，即使代理票据已消费、ThreadLocal已清除或本次修复失败，也不再次尝试。

- 不读取前端同名参数/header作为已执行结论，不允许客户端通过伪造标记关闭修复。
- 不把某个类处理过一次等同于整个响应已修复；不同修复ID和不同应用有独立标记。
- ThreadLocal只围绕本应用的同步嵌套分派，阻止本监听器再次包裹自己；finally清除。它不能替代请求级的逐修复标记，更不能让Events停止调用其他监听器。
- 不用JVM全局Set缓存请求ID；request销毁后标记自动释放，线程复用不影响下一请求。
- 生产修复入口要求可识别的HTTP request；没有请求身份时保留原响应，不执行无法去重的修复。异步包装、跨HTTP转发或跨节点要重新设计/验证作用域。

内部代理还必须验证服务端一次性票据并绑定当前Exchange，防止客户端绕过原命令直接调用代理。服务端固定源命令与票据是入口保护；去重标记本身不代替鉴权。

#### 每项修复独立成类，Controller只负责编排入口

职责与当前实现如下：

| 层次 | 实现 | 职责 |
|---|---|---|
| 监听 | FormConfigListener | 精确命令匹配、保护自身重入、建立内部票据 |
| 继续分派 | NativeCommandContinuation | 原身份进入完整监听链，服从其他监听最终cmd/参数 |
| Controller | FormConfigController | 调用继续分派，再将最终响应交给修复链 |
| 固定注册表 | CommandResponseFixes | 按cmd注册修复列表，不接收客户端类名或排序 |
| 修复链 | ResponseFixChain | 逐修复去重、有序传递结果、记录各项统计 |
| 独立修复 | NumericFormatFix实现ResponseFix | 只补自己的配置，不重新分派、不写业务数据 |

Controller在继续执行后只调用：

```java
String result = NativeCommandContinuation.execute(outer, incoming, user);
return CommandResponseFixes.apply(SOURCE_CMD, result, request);
```

同一cmd注册`List.of(new FixA(), new FixB())`后，A接收原始结果，B接收A成功处理后的结果。每个修复有稳定且唯一的id，返回`Result(body, changes, recognized)`；无变化返回原字符串，已有配置保留、重复执行应幂等。注册和完整接口见[补丁应用说明](../../通用脚手架/aws7/com.awspaas.user.apps.fix.aws7/README.md)。

可选兼容修复B失败时，保留A已完成的结果，再继续C；不回退到整份原始响应，也不让半成品可变JSON污染前一项。当前实现以不可变字符串传递，每项自行解析。安全过滤和强制合规不能套用“失败跳过”策略，应独立定义失败关闭行为。

#### 验收必须验证双方修改，而不只看回调日志

本次临时独立应用按参考的“参数标记→Events→fireCmd最终目标”实现，只对明确测试请求生效，并添加合成响应标记。正式补丁仍做format补齐。实际验证：

| 注册/包装顺序 | 请求 | 结果 |
|---|---|---|
| 临时应用→正式补丁→原生 | 单请求、4并发 | 双方响应修改都保留；每请求原生BEFORE/AFTER各1次，数值修复1次 |
| 正式补丁→临时应用→原生 | 单请求、4并发 | 其他应用仍能进入；双方修改都保留，计数同上 |

逐修复测试还覆盖：同请求再次进入链，A已执行则跳过A，未执行B继续；单项失败不在同请求反复重试；不同应用同名短修复ID不互相屏蔽。总计138项断言通过。原生命令的实际执行次数由临时应用观察BEFORE/AFTER确认，不用本应用代理次数代替。

状态中的`continuations`表示本应用继续分派次数，不等于最终原生命令执行次数；`responseFixChains`中每项记录`calls/changes/failures/duplicateSkipped`。日志不记录完整响应、SID或敏感参数。验证结束临时应用已暂停，没有把测试类打进正式补丁包；用户提供的参考工程未改动，未整包部署到远端。

证据见[跨应用监听串联记录](../../mcp/examples/7-cross-app-listener-chain-20261208.json)，测试夹具见[独立应用源码](../../mcp/examples/java7cmdchain/README.md)。本次验证是7.2.1.0725单节点同步转发，不代表其他插件主动抛异常、异步转发、全部权限矩阵或其他补丁版本也已通过。

## 5. 会话与无会话命令

常规请求要求有效 `sid`，框架据此构造 `UserContext`。Vue 页面通常从页面上下文取得会话：

```text
$this.AWSPageContext.settingParam.sessionId
```

官方支持关闭 Session 校验：

```java
@Mapping(
    value = "com.example.order_publicCallback",
    session = false,
    noSessionEvaluate = "说明已经评估的安全影响",
    noSessionReason = "说明必须匿名访问的业务原因"
)
```

`session = false` 表示平台无法识别请求者，属于高风险入口。除非协议确实要求匿名回调，否则不要使用；必须另行实现签名校验、时间戳/随机数、防重放、来源限制、速率限制和审计，且匿名入口不得直接接受任意用户 ID 后执行高权限操作。

## 6. View 与响应

### 6.1 `ActionWeb`

View 继承：

```java
com.actionsoft.bpms.commons.mvc.view.ActionWeb
```

构造时传入当前 `UserContext`，通过 `getContext()` 获取会话和身份信息：

```java
package com.example.order.web;

import com.actionsoft.bpms.commons.mvc.view.ActionWeb;
import com.actionsoft.bpms.commons.mvc.view.ResponseObject;
import com.actionsoft.bpms.server.RequestParams;
import com.actionsoft.bpms.server.UserContext;

public class OrderView extends ActionWeb {

    public OrderView(UserContext me) {
        super(me);
    }

    public String queryOrders(RequestParams params) {
        String keyword = params.get("keyword");
        // 服务端校验参数和业务权限，再调用 BO/DAO/SDK。

        ResponseObject response = ResponseObject.newOkResponse();
        response.put("items", java.util.Collections.emptyList());
        return response.toString();
    }
}
```

### 6.2 HTML 页面

页面模板放在 App 的 `template/page` 目录（部署后对应 `%AWS_HOME%/apps/install/%appId%/template/page`），文件名区分大小写。使用 `<#变量名>` 接收模板变量：

```java
Map<String, Object> data = new HashMap<>();
data.put("page_title", "订单查询");
data.put("sid", getContext().getSessionId());

return HtmlPageTemplate.merge(
    "com.example.order",
    "orderList.html",
    data);
```

模板由 `HtmlPageTemplate.merge(appId, templateName, data)` 渲染。插入 HTML 或 JavaScript 上下文的数据必须按上下文转义，不要把用户输入直接拼入脚本。

### 6.3 JSON / XML

非 HTML 响应使用：

```text
com.actionsoft.bpms.commons.mvc.view.ResponseObject
```

| 状态 | `result` 值 | 含义 |
|---|---|---|
| `ResponseObject.SUCCESS` | `ok` | 处理成功 |
| `ResponseObject.WARNING` | `warning` | 处理完成但有警告 |
| `ResponseObject.ERROR` | `error` | 处理失败 |

前端只在 `result == "ok"` 时读取 `data`；其他情况读取 `errorCode` 和 `msg` 并按业务处理。`msg` 用于面向用户的补充信息，不应包含堆栈、SQL、服务器物理路径、密钥或内部对象详情。

常用构造入口包括：

```java
ResponseObject.newOkResponse();
ResponseObject.newOkResponse("处理成功");
ResponseObject.newWarnResponse("数据已变更，请刷新后确认");
ResponseObject.newErrResponse("保存失败");
```

构造器和方法签名可能随平台版本变化，编译时以目标版本 JavaDoc 为准。

## 7. 五类请求地址

| 地址 | 成功响应类型 | 用途 |
|---|---|---|
| `./w` | `text/html` | 返回普通 Web 页面 |
| `./jd` | `application/json` | 返回 `ResponseObject` JSON |
| `./xd` | `application/xml` | 返回 `ResponseObject` XML |
| `./df` | `application/octet-stream` | 文件下载；失败或鉴权不通过时返回 JSON |
| `./uf` | `application/json` | 文件上传 |

框架允许 GET 或 POST，但产生状态变化的命令应使用 POST。普通请求包含 `sid` 和 `cmd`；其中 `cmd` 以 App ID 为前缀、以下划线连接动作名并区分大小写。

Vue/AWSUI 请求示例：

```javascript
$this.awsuiaxios.post({
  url: 'jd',
  data: {
    cmd: 'com.example.order_queryOrders',
    sid: $this.AWSPageContext.settingParam.sessionId,
    keyword: form.value.keyword
  }
}).then((result) => {
  if (result.result === 'ok') {
    tableData.value = result.data.items
    return
  }
  $this.$message({ type: 'warning', message: result.msg })
}).catch((error) => {
  $this.$message({ type: 'error', message: error.msg || '请求失败' })
})
```

平台封装可能自动从 `settingParam` 携带会话，但不要在脱离 App 页面上下文的调用中假定 `sid` 一定存在。Session 不应写入日志、持久化业务表或跨系统长期传递。

## 8. 文件上传与下载

App 文件必须通过 DC 机制处理，不能把服务器任意目录暴露给客户端。

上传入口为 `uf`，官方组件 URL 形如：

```text
uf?sid={sid}&appId={appId}&repositoryName={repositoryName}
  &groupValue={groupValue}&fileValue={fileValue}
```

这五个参数都是官方组件要求的参数。服务端应注册对应 `DCPluginProfile` 和文件处理器，并在处理器中校验文件类型、大小、归属和访问权限。客户端的扩展名过滤只改善交互，不能替代服务端校验。

下载地址必须由 `DCContext.getDownloadURL()` 生成：

```java
DCContext context = new DCContext(
    me,
    SDK.getDCAPI().getDCProfile(appId, repositoryName),
    appId,
    groupValue,
    fileValue,
    fileName);

String downloadUrl = context.getDownloadURL();
```

不要手工拼接 `df` 下载地址。DC 仓库注册、临时文件、匿名下载和对象存储见 [DC 文件处理器](./DC文件处理器.md)。

### 正式卡片单条查询与附件地址

6.3GA 盘点应用的 `com.awspaas.user.apps.smoorecig.assets.nonstation.card.asset_detail` 通过 `/portal/r/jd` 接收表单编码的 `sid` 及 `assetCode` 或 `barcode`。参见[浏览器调用示例](./examples/asset-detail.mjs)。本地标签打印内容为 `AS_NN_ID`，无需计划号或任务号。先限定当前用户保管或归口管理、未删除，再按编码精确匹配，读取至多两条做唯一性判断。零条与无权访问统一返回 `NOT_FOUND`，同码多条返回 `AMBIGUOUS_ASSET_CODE`。成功时 `data` 是单个对象。`ledger_list` 的 `keyword` 仍按名称及编码模糊搜索，不能用其首条代替精确查询。

`data.fields` 返回 `BO_EU_AS_NN_AN_CARD` 当前行的全部物理列，共 25 个业务字段和 9 个系统字段。数据库空值保留为 JSON `null`，空字符串仍为 `""`。后续新增并落表的字段随接口返回，前端不应依赖固定列数或顺序。字典名称和 `data.attachments` 仍在 `fields` 外单独返回。

2026-12-18 本地对照 BO 定义逐张核验了 30 张可见卡片，每张都返回 34 个键，包含 `"AS_NN_CHANGE_TIME": null`。本次只调整卡片详情的查询列和空值输出，台账可见范围、删除过滤及精确匹配规则不变。

实现时在原权限与编码条件下读取 `C.*`，并仅对此 CMD 的成功响应使用 `JSON.toJSONString(response.toJSONObject(), SerializerFeature.WriteMapNullValue)`，避免默认序列化省略空值。新增敏感列前需复核该接口的可见范围。

按已授权卡片 BO.ID 及 `AS_NN_ENTITY_PICTURE` 调用 `SDK.getBOAPI().getFiles`，校验卡片应用、BO、行和字段，再用当前会话生成下载地址。将平台 `./df` 相对于 `SDK.getConfAPI().getPortalUrl()` 下的 `r/` 解析，保留已编码的查询串。前端直接读取 `data.attachments[].fileName` 和 `downloadUrl`，空数组表示无附件。不要把包含会话的地址持久化或放入报告。

2026-12-18 本地实测精确查卡和 30 张空附件卡片。多文件及绝对地址仅完成隔离验证。另查历史盘点任务的一份附件，平台响应 HTTP 200 且声明为图片，内容却是下载错误 JSON，提示源文件缺失。需同时检查响应内容、文件存储与当前会话。该历史样例来自盘点任务，不能用来判定带附件卡片下载是否成功。

#### 卡片字段对照表

下表列出 `data.fields` 中的原始字段。读取资产编码用 `data.fields.AS_NN_ID`，读取卡片主键用 `data.fields.ID`。展示实物照片时直接使用 `data.attachments` 中的 `fileName` 和 `downloadUrl`。

##### 业务字段（25 个）

字段名、标题和排列顺序取自 2026 年 12 月 18 日本地 6.3GA 的 `BO_EU_AS_NN_AN_CARD` 模型。

| 字段名 | 字段标题 |
|---|---|
| `AS_NN_ID` | 非固定资产编码 |
| `AS_NN_NAME` | 非固定资产名称 |
| `AS_NN_TYPE` | 非固定资产类别 |
| `AS_NN_PRICE` | 非固定资产原值 |
| `AS_NN_SPECIFICATION` | 规格型号 |
| `AS_NN_COUNT` | 数量 |
| `AS_NN_STORE_DATE` | 入库日期 |
| `AS_NN_COMPANY_ID` | 公司编码 |
| `AS_NN_COMPANY` | 公司名称 |
| `AS_NN_FACTORY` | 归属厂区 |
| `AS_NN_CENTER_COST_ID` | 成本中心编码 |
| `AS_NN_DEPARTMENT` | 归属部门 |
| `AS_NN_POSITION` | 位置 |
| `AS_NN_MANAGER_ID` | 资产管理员工号 |
| `AS_NN_MANAGER` | 资产管理员 |
| `AS_NN_GK_MANAGER_ID` | 归口管理员工号 |
| `AS_NN_GK_MANAGER` | 归口管理员 |
| `AS_NN_STATUS` | 资产状态 |
| `AS_NN_CHANGE_USER` | 闲置变更人 |
| `AS_NN_CHANGE_TIME` | 闲置变更时间 |
| `AS_NN_TAKE_PICTURE` | 是否需求拍照 |
| `AS_NN_ENTITY_PICTURE` | 实物照片 |
| `IS_DELETE` | 是否删除 |
| `DELETE_USER` | 删除人 |
| `DELETE_TIME` | 删除时间 |

##### 系统字段（9 个）

字段标题取自平台《BO 表全局结构》。`ORGID` 对应创建人所在单位，`BINDID` 对应卡片绑定的流程或仅存储实例。

| 字段名 | 字段标题 |
|---|---|
| `ID` | 主键唯一索引 |
| `ORGID` | 单位ID |
| `BINDID` | 绑定关系ID |
| `CREATEUSER` | 创建人 |
| `CREATEDATE` | 创建日期 |
| `UPDATEUSER` | 修改人 |
| `UPDATEDATE` | 修改日期 |
| `PROCESSDEFID` | 流程定义ID |
| `ISEND` | 是否结束 |

## 9. 数据访问选型

| 数据来源 | 使用方式 | 约束 |
|---|---|---|
| AWS BO 数据 | `SDK.getBOAPI()` / BO 查询 API | 业务表优先使用 BO 建模和平台 API |
| 自建本地物理表 | `ModelBean` + `DaoObject` / `DBSql` | 遵守 App 表名前缀、安装和升级脚本规范 |
| App 缓存 | `Cache<K,V>` + `CachePluginProfile` | 节点重启后通过 `load()` 重建；见 [Cache 缓存](./Cache缓存.md) |
| 外部系统 | `SDK.getCCAPI()` 后获取连接器 | 连接器 App 必须已安装、启动且许可支持 |
| 服务编排 | `SDK.getDataflowAPI(dataflowId)` | 编排服务 App 必须已安装、启动且许可支持 |

### 9.1 `ModelBean` 与 DAO

`ModelBean` / `IModelBean` 可把业务实体转换为 JSON、XML，也可作为 DAO 与 Cache 的数据对象。访问自建单主键表时，可继承 `DaoObject<T>`，实现：

- `entityName()`：物理表名。
- `rowMapper()`：把 `ResultSet` 转为业务实体。
- `insert(T)`、`update(T)`：按业务需要实现或复用父类能力。

复杂查询使用 `DBSql`。SQL 值必须通过占位符或命名参数绑定，不能拼接用户输入；只查询所需列并限制结果规模。

### 9.2 事务和连接释放

官方 DAO 页面在同一节同时出现“框架自动接管事务与资源释放”和“AWS DAO 未接管 JDBC 事务及 `Connection` 自动释放”的表述，不能据此承诺统一自动事务。

Agent 应采用保守规则：

- 通过当前版本 API/运行环境确认事务边界，不因代码运行在 Controller 中就假定多次写操作原子提交。
- 自行通过 `DBSql.open()` 获得的新连接，必须按当前版本规范提交或回滚，并最终通过 `DBSql.close()` 释放。
- 不把外部 HTTP、消息发送等长耗时操作放入数据库事务；需要一致性时设计状态表、幂等和补偿。
- 平台 BO 与自建 JDBC 表混合写入时，必须做目标版本集成测试。

### 9.3 CC 和 Dataflow

CC API 用于访问 RDS、HTTP、SOAP、Elasticsearch、Redis、MongoDB、FTP、消息中间件等连接模型。具体连接器获取方法和参数随连接器及版本变化，只从 `SDK.getCCAPI()` 进入并核对对应 JavaDoc，不猜测 `getXXXAPI` 签名。

同步执行 Dataflow 的官方示例结构：

```java
Map<String, Object> input = new HashMap<>();
Map<String, Object> parameters = new HashMap<>();
String userId = "当前用户账号"; // 按目标版本 UserContext API 获取真实账号
parameters.put("uid", userId);
input.put("parameters", parameters);

Integer versionNo = null; // null 表示使用最新版本
ResponseObject result = SDK.getDataflowAPI(dataflowId)
    .execDataflowSync(input, versionNo, 60, TimeUnit.SECONDS);
```

调用方应设置明确超时，并根据 `result` 和返回数据判断业务结果。不要因为 HTTP 请求仍在等待就无限延长同步编排时间。

## 10. 异常处理

AWS MVC 顶层会按请求类型转换未处理异常：`./w` 返回 HTML，`./jd` 返回 JSON，`./xd` 返回 XML；底层 Java 或非 AWS 异常通常被封装为 `500`。

常见错误：

| 错误码 | 场景 / 常见异常 |
|---|---|
| `400` | 参数缺失或格式错误，`AWSIllegalArgumentException` |
| `401` | 无效会话或网络 API 鉴权失败；官方说明部分场景仅适用于 SOAP/REST Web 层 |
| `403` | 有效请求但操作被禁止，`AWSForbiddenException` |
| `404` | 资源不存在，`AWSObjectNotFindException` |
| `405` | 请求方法不允许；部分场景仅适用于 REST Web 层 |
| `408` | 请求超时；部分场景仅适用于 SOAP/REST Web 层 |
| `500` | 未分类服务端异常 |
| `520` / `521` / `530` | 引擎、传输转换、App 容器错误 |
| `7xx` | 平台实例或 App 可用性状态 |
| `800` | 许可或配额限制 |

使用规则：

- 参数、无权访问和对象不存在可抛出对应 AWS 异常，让平台 `cmd` 请求框架形成统一响应。
- 只有能恢复、补偿、补充上下文或转换为明确业务错误时才捕获异常。
- 不要无差别 `catch (Exception)` 后返回 `ok`；若确需兜底，必须记录服务端日志并返回失败。
- 前端同时处理 Promise/网络失败和 `ResponseObject.result != "ok"` 两条失败路径。
- 不把技术异常原文直接展示给最终用户；日志中记录关联 ID、`cmd` 和必要上下文，但不记录 Session、密钥和敏感数据。

## 11. 国际化

当前语言可从 `UserContext.getLanguage()` 获得。Java 侧官方示例使用：

```java
String text = SDK.getAppAPI().i18NValue(appId, me, "order.saved");
```

`i18NValue` 的大小写及签名必须以目标版本 JavaDoc 为准。

HTML/JavaScript 模板使用：

```html
<title><I18N#PageTitle></title>
```

App 多语言资源放在 `/i18n/` 目录，可建立 `resource.xml`：

```xml
<locale-config>
    <lang>
        <item key="PageTitle">
            <cn><![CDATA[订单管理]]></cn>
            <en><![CDATA[Order Management]]></en>
            <big5><![CDATA[訂單管理]]></big5>
        </item>
    </lang>
</locale-config>
```

同一 App 内 `item/@key` 不允许重复。除 `cn`、`en`、`big5` 外可按平台已配置语言扩展；不要在 Java、HTML 和 JavaScript 中分别维护三套硬编码文案。

## 12. 部署与排错

官方完整示例把编译后的后端 JAR 放入：

```text
%AWS_HOME%/apps/install/%appId%/lib
```

页面模板和 Web 请求配置属于该 App 的 Web 资源。部署后检查：

1. App 已安装并处于可用状态，JAR 位于正确 App 的 `lib` 目录。
2. 使用的是 AWS `@Controller` / `@Mapping` 包。
3. 前端 `cmd` 与 `@Mapping` 完全一致，普通请求不要求存在 `action*.xml`。
4. 只有 POST 原始 body 等特殊绑定需要时才检查 `action*.xml`；若使用，确认它以 UTF-8 无 BOM 保存，文件名符合 `action*.xml`，且 `cmd-bean/@name` 与 `@Mapping` 一致。
5. 使用 `action*.xml` 时，特殊参数来源、名称和大小写声明正确；未使用时按 Controller 参数或 `RequestParams` 读取名称检查普通参数。
6. 常规请求有有效 `sid`，无会话命令已经过独立安全评审。
7. `./w`、`./jd`、`./xd` 与实际返回类型匹配。
8. SQL、BO、CC、Dataflow 和 DC 的依赖 App、许可、权限与超时正确。
9. 查看平台日志中的错误码、`cmd` 和根异常，不只看浏览器提示。
10. 使用 `cmd` 拦截时，确认 Profile 已注册、递归标记有效、原命令采用固定白名单、各增强阶段均有失败回退，并回归验证平台升级后的参数和响应结构。

## 12.1 `CONSOLE_SYS_GLOBAL_CONFIG_PAGE` 的页面与配置 API（7.1GA 实测反编译）

`CONSOLE_SYS_GLOBAL_CONFIG_PAGE` **本身只负责返回全局配置页面 HTML**，不是表单数据查询或保存接口。7.1GA 的 `SysServiceController.getGlobalConfigPage(UserContext)` 将请求交给 `MSAWeb.getGlobalConfigPage()`，最终加载 `_platform.infra` 的 `console.microservice.global.config.vue.htm` 页面。

页面加载后，Vue 页面通过 `POST ./jd` 调用：

| 操作 | cmd | 请求参数 | 后端映射 | 作用 |
|---|---|---|---|---|
| 系统设置取数 | `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_GET` | 无 | `SysGlobalConfigController.getSysGlobalConfig(UserContext)` | 读取平台访问地址、移动端地址、语言及微服务对象存储配置 |
| 系统设置保存 | `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_SAVE` | `body`（整个 `SysGlobalSystemConfig` JSON 字符串） | `SysGlobalConfigController.saveSysGlobalConfig(UserContext, String body)` | 保存系统设置 |
| 安全设置取数 | `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_SECURITY_GET` | 无 | `getSysGlobalConfigSecurity(UserContext)` | 读取密码、会话等安全参数 |
| 安全设置保存 | `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_SECURITY_SAVE` | `body`（`SysGlobalSecurityConfig` JSON 字符串） | `getSysGlobalConfigSecurity(UserContext, String body)` | 保存安全设置 |

### 取数链路

- **微服务模式**：`NacosServiceApi.getInstance().getConfig(...)` 读取 `ProperyUtil.getGlobalS3StoreConfigDataId()` 对应的 Nacos 配置，分组来自 `AuditNacosConfig.getNacos_group()`；返回内容解析为 `SysObjectStore`，其中 `sercetKey` 通过 `Passwd.decrypt(...)` 解密后组装到 `SysGlobalSystemConfig`。平台地址、移动端地址和语言来自 `AWSPortalConf`。
- **非微服务模式**：不查询数据库，也不调用 Nacos；直接从 `AWSPortalConf` 取平台地址、移动端地址和语言，配一个空的 `SysObjectStore` 组装返回值。
- 页面取数不是调用 `CONSOLE_SYS_GLOBAL_CONFIG_PAGE` 的返回值二次解析，而是页面打开后单独调用上述 `*_GLOBAL_CONFIG_GET` 命令。

### 保存链路

- **微服务模式**：先将 `body` 解析为 `SysGlobalSystemConfig`，取出 `sysObjectStore`，通过 `Passwd.encrypt(...)` 加密 `sercetKey`，调用 `NacosServiceApi.saveConfig(dataId, group, JSON)` 写入对象存储配置；随后调用 `SysGlobalConfigInit.saveMicroSysGlobalSystemConfig(body)`，把系统配置应用到 `AWSPortalConf.setAllGlobalSystemNacosConfig(...)` 和 `PortalConfig.getInstance().setSystem(...)`，并将门户配置同步/回写到 Nacos 配置文件。
- **非微服务模式**：调用 `SysGlobalConfigInit.saveSysGlobalSystemConfig(body)`，由 `AWSPortalConf.setAllGlobalSystemNacosConfig(...)` 和 `PortalConfig.getInstance().setSystem(...)` 更新运行时配置；没有 Nacos 保存步骤。
- 安全设置保存走另一条链路：`saveSysGlobalSecurityConfig` 更新 `AWSPortalConf.setAllGlobalSecurityNacosConfig(...)` 和 `PortalConfig.getInstance().setSecurity(...)`；微服务模式下还会刷新门户和服务端 Nacos 配置。

### 安全设置表单字段的来源与取值方法

安全设置页返回的 `SysGlobalSecurityConfig` 不是从业务表查询出来的，而是由 `SysGlobalConfigController.readSysGlobalSecurityConfig()` 逐项从平台配置缓存读取。字段来源如下：

| 页面字段 | 返回时调用的方法 | 原始配置来源 | 单位/说明 |
|---|---|---|---|
| `pwdDefault` 默认密码 | `AWSPortalConf.getSecurityPwdDefault()` | `bin/conf/aws-portal.xml` 的 `<security pwdDefault="...">` | 字符串；不应在日志中打印实际值 |
| `minPwdLength` 密码最小长度 | `AWSPortalConf.getSecurityMinPwdLength()` | `aws-portal.xml` 的 `security.minPwdLength` | 整数；0 表示不限制（以平台配置说明为准） |
| `maxPwdLength` 密码最大长度 | `AWSPortalConf.getSecurityMaxPwdLength()` | `aws-portal.xml` 的 `security.maxPwdLength` | 整数；初始化逻辑会将异常值归一到平台允许范围 |
| `pwdComplexity` 复杂密码 | `AWSPortalConf.isSecurityPwdComplexity()` | `aws-portal.xml` 的 `security.pwdComplexity` | 布尔值；复杂度正则还可由 `pwdComplexityRegular` 等属性控制 |
| `pwdCycle` 密码有效期 | `AWSPortalConf.getSecurityPwdCycle()` | `aws-portal.xml` 的 `security.pwdCycle` | 天 |
| `failLockedTimes` 登录失败锁定次数 | `AWSPortalConf.getSecurityFailLockedTimes()` | `aws-portal.xml` 的 `security.failLockedTimes` | 次 |
| `unlockTime` 自动解锁时间 | `AWSPortalConf.getSecurityUnlockTime()` | `aws-portal.xml` 的 `security.unlockTime` | 配置缓存是毫秒，页面返回时除以 `1000*60` 转为分钟 |
| `pwdChange` 是否允许修改密码 | `AWSPortalConf.isSecurityPwdChange()` | `aws-portal.xml` 的 `security.pwdChange` | 布尔值 |
| `sessionIdleTime` 会话空闲时间 | `AWSServerConf.getMainServerSessionIdleTime()` | `bin/conf/server.xml` 中 `name="mainServer"` 的 `<connector sessionIdleTime="...">` | 配置缓存是毫秒，页面返回时除以 `1000*60` 转为分钟 |

可以在平台代码中直接读取这些值：

```java
int min = AWSPortalConf.getSecurityMinPwdLength();
int max = AWSPortalConf.getSecurityMaxPwdLength();
boolean complexity = AWSPortalConf.isSecurityPwdComplexity();
String defaultPwd = AWSPortalConf.getSecurityPwdDefault();
long unlockMinutes = AWSPortalConf.getSecurityUnlockTime() / 1000L / 60L;
int failTimes = AWSPortalConf.getSecurityFailLockedTimes();
int cycleDays = AWSPortalConf.getSecurityPwdCycle();
boolean canChange = AWSPortalConf.isSecurityPwdChange();
long idleMinutes = AWSServerConf.getMainServerSessionIdleTime() / 1000L / 60L;
```

如果需要得到和页面完全一致的 JSON，优先调用平台内部的读取方法：

```java
SysGlobalSecurityConfig cfg =
    ((SysGlobalConfigController) ...).readSysGlobalSecurityConfig();
```

独立应用通常不应直接实例化平台 Controller；更稳妥的做法是按上述公开静态 Getter 组装自己的只读 DTO，或者监听 `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_SECURITY_GET` 读取返回值。

保存时，平台将 `body` 反序列化为 `SysGlobalSecurityConfig`，随后调用：

```java
AWSPortalConf.setAllGlobalSecurityNacosConfig(cfg);
```

这个方法会更新上述密码配置，并通过：

```java
AWSServerConf.setMainServerSessionIdleTime(
    cfg.getSessionIdleTime() * 1000L * 60L
);
```

更新会话空闲时间。因此做保存前校验时，应按页面单位（分钟/天/次数）校验，调用平台 Setter 或原生保存链路时再遵循平台的毫秒换算，不要把分钟值直接写入毫秒字段。

### 对 CMD 监听/审计改造的意义

如果要校验或改写系统设置，不能只监听 `CONSOLE_SYS_GLOBAL_CONFIG_PAGE`：它只返回页面。应分别监听 `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_GET/SAVE`；若还要覆盖“安全设置”页，则另行监听 `CONSOLE_SYS_MSA_SERVICE_GLOBAL_CONFIG_SECURITY_GET/SAVE`。保存校验的输入主体是 `body`，而不是页面 cmd 的普通参数。

**证据范围**：以上 API 名称、Controller 映射、Nacos/运行时配置调用链来自本机 `${AWS7_HOME}/bin/lib/aws-infrastructure-service-7.1.GA.jar` 反编译和本机 `_platform.infra/microserviceConfig/js/chunck-Main-e4a920d3.js` 前端代码核对；尚未在页面上实际点击保存真实平台配置，未改变现有全局配置。

### 12.2 数据窗口页面命令与其他监听器共存（本机7.1GA核对）

本机同时存在 `com.awspaas.user.apps.servicemanager` 的 `WorkFlowfilter`，它也在 `CMD_ACCEPT` 阶段识别 `CLIENT_DW_PORTAL`，将命令转为 `com.awspaas.user.app.service.dwquery`，并设置 `service_retry_flag=1`。数据窗口全局脚本应用不能假设自己是唯一监听器。

全局脚本应用使用独立代理命令、独立请求上下文票据和 `innerRun` 继续原生链路；继续分派时会重新通知其他监听器，且只用本应用 ThreadLocal 抑制自身递归，不抑制 `servicemanager` 或其他应用。因此共存原则是：

- 其他监听器先改写命令时，本应用应识别最终命令并继续，不覆盖其他应用参数；
- 本应用的代理入口只接受本应用在当前 Exchange 上创建的一次性票据；
- 不清理其他应用的 `service_retry_flag`、`pre_cmd` 等参数；
- 不在监听器外再次手动广播 `CMD_ACCEPT`；
- 本应用只在最终返回 HTML 阶段注入资源，不能修改数据查询命令。

静态证据：本机 `com.awspaas.user.apps.servicemanager` 的 `WorkFlowfilter` 明确包含 `CLIENT_DW_PORTAL -> com.awspaas.user.app.service.dwquery`，其 `ServiceUtil.goToCmd` 会再次执行事件分派后按当前 Exchange 命令调用 `fireCmd`；全局脚本应用的 `NativeCommandContinuation` 采用 `DispatcherRequest.innerRun`。本次临时探针未保留在正式 JAR 中，验证后已恢复原 JAR。

### 6.4GA 数据窗口监听适配

[6.4 独立工程](../../通用脚手架/aws64/README.md)使用 Java 8 字节码。6.4 的 `DispatcherRequest` 缺少 `innerRun`，`RequestContext` 也没有 7 版的 `getRequestContext().getReq()`。按本机 `run()` 字节码，[继续分派](../../通用脚手架/aws64/src/main/java/com/awspaas/user/apps/dwglobalassets/service/NativeCommandContinuation.java)在新上下文中广播一次 `CMD_ACCEPT`，再将监听链处理后的 Exchange 交给 `execute(IOWriter)`，保留原生检查，最后恢复外层上下文。7 版 `innerRun` 自带广播，不能额外重复广播。

[监听器](../../通用脚手架/aws64/src/main/java/com/awspaas/user/apps/dwglobalassets/event/DataWindowPortalListener.java)只接管 `CLIENT_DW_PORTAL`、`CLIENT_DW_VUE_PORTAL` 的 Web 响应。配置只剩 CSS 时仍需接管。资源未加载时检查 `_bpm.portal` 模板标记、`/portal/apps/` 前缀和应用参数。本机 6.4GA 已用独立无头浏览器验证两个入口及表格刷新，详见[真实平台验证](../../通用脚手架/aws64/README.md#本机-64ga-真实平台验证)。其他应用监听顺序和业务行为尚未独立验证。

## 13. Agent 实施清单

- 先确定请求返回 HTML、JSON、XML 还是文件，再选择 `w/jd/xd/uf/df`。
- 为 `cmd` 使用 App ID 前缀，并同步维护前端和 `@Mapping`；只有使用 POST 原始 body 等特殊参数绑定时才增加并维护 `action*.xml`。
- 只有改造平台通用命令时才注册调度拦截器；保存原命令、设置递归标记、禁止任意 `cmd` 转发，并保证增强异常不会中断原命令。
- 默认保留 Session 校验；匿名入口必须有替代鉴权与防重放设计。
- Controller 保持薄层；业务逻辑进入 View/Service，数据访问进入 BO API 或 DAO。
- 所有输入在服务端做类型、长度、枚举、业务归属和权限校验。
- 写操作使用 POST，并按重试可能性设计幂等键。
- 使用 `ResponseObject` 统一成功、警告、错误和数据结构。
- 优先使用 BO 与 Java SDK；自建表才使用 DAO/DBSql，且明确事务和连接责任。
- 外部访问使用 CC/Dataflow 的受控连接配置，不在代码中硬编码凭据。
- 文件必须经过 DC，下载 URL 由 `DCContext` 生成。
- 前端处理业务失败和网络异常，后端日志不泄露 Session 或敏感参数。
- 所有 `com.actionsoft.*` 方法签名在目标平台依赖中编译确认。

## 官方依据

- [技术架构](https://docs.awspaas.com/7#/article/1672055588498223106?bookId=821116598361534464)
- [后端控制器](https://docs.awspaas.com/7#/article/1672055892358770689?bookId=821116598361534464)
- [数据访问](https://docs.awspaas.com/7#/article/1672056267946110978?bookId=821116598361534464)
- [ModelBean 封装](https://docs.awspaas.com/7#/article/1672056758293803009?bookId=821116598361534464)
- [DAO 封装](https://docs.awspaas.com/7#/article/1672056811716653057?bookId=821116598361534464)
- [Cache 缓存](https://docs.awspaas.com/7#/article/1672056870436909057?bookId=821116598361534464)
- [CC API](https://docs.awspaas.com/7#/article/1672056925399068674?bookId=821116598361534464)
- [Dataflow](https://docs.awspaas.com/7#/article/1672056974749249537?bookId=821116598361534464)
- [View 视图](https://docs.awspaas.com/7#/article/1672056069282902018?bookId=821116598361534464)
- [提交请求](https://docs.awspaas.com/7#/article/1672058153713577985?bookId=821116598361534464)
- [异常处理](https://docs.awspaas.com/7#/article/1641282169959895041?bookId=821116598361534464)
- [国际化](https://docs.awspaas.com/7#/article/1641282197667467265?bookId=821116598361534464)
- [开发示例](https://docs.awspaas.com/7#/article/1662998317910765569?bookId=821116598361534464)

资料核对日期：2026-09-02。官方示例和当前项目依赖可能存在版本差异，开发前必须在目标平台编译并验证请求、事务和权限行为。
