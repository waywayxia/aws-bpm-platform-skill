# API 接口发布

本文整理开发者指南“API 架构 → API 接口发布”的全部内容，供 Agent 在 AWS PaaS 中实现并通过 **CC 连接服务**向第三方系统发布接口。平台支持三种发布形态：Web API、RESTful API、SOAP API；它们都不是普通 AWS `cmd`，也不同于 App 间调用的 ASLP。

> **版本前提**：本文主体按 **6.4GA–7.x** 书写（`jakarta.*` 命名空间、身份/访控/流控/上下线策略齐全）。
> **6.3GA 同样支持 Web / RESTful / SOAP 发布**，但 JAX-RS、JAXB 使用 `javax.*`，
> `ApiResponse` 所在 JAR 不同，策略类配置从 6.4.1 起才逐步提供。
> 在 6.3 上开发或迁移前先读 [§4.5](#45-63ga-的发布差异)。

## 1. 先选择发布形态

| 形态 | 代码入口 | 请求/响应 | 优先场景 |
|---|---|---|---|
| Web API | `@Controller(type = HandlerType.OPENAPI)` + `@Mapping` | 平台签名协议；响应 JSON 或 XML | 外部系统调用稳定的方法式 API，优先使用平台客户端或按协议签名 |
| RESTful API | `@Controller(type = HandlerType.RESTFUL)` + JAX-RS | HTTP 资源路径、方法、状态及媒体类型 | 需要标准 HTTP/REST、Swagger/OpenAPI 文档或多语言客户端 |
| SOAP API | JAX-WS `@WebService`；可叠加 OPENAPI 注解 | SOAP XML、WSDL | 对方工具必须依赖 WSDL、可视化字段映射或既有 SOAP 体系 |
| ASLP | 实现 `ASLP` 并注册 `ASLPPluginProfile` | PaaS 私有 App 服务协议，可选 HTTP | AWS App 之间互操作、依赖管理和统一用户 Session 场景 |

官方建议多数第三方集成优先考虑 Web API；只有调用方确实依赖 WSDL 构建调用时，再优先考虑 SOAP。RESTful API 适合明确的资源语义，不应把所有操作都塞进一个 POST 方法。

## 2. 三类发布服务的共同流程

1. 在 App Java 工程中编写服务类并增加对应注解。
2. 编译成 JAR，放入自己的 App `lib` 目录；依赖的第三方 JAR 一并放入该目录。
3. 进入 **CC 连接服务 → 发布**：Web/RESTful 选择“HTTP API”，SOAP 选择“Web Service”。
4. 配置在线文档说明并检查平台识别到的方法、参数与返回结构。
5. 创建并绑定身份策略；若发布时未绑定，调用时仍必须指定平台内已有身份策略，三种发布 API 都不支持无身份策略调用。
6. 按需创建并绑定访控策略、流控策略。
7. 使用 Postman、Swagger UI、SoapUI 或客户端进行正反向测试。
8. 在发布列表切换服务上下线；下线服务不可调用。

开发环境首次没有动态加载 SOAP 服务时，官方建议重启本地 AWS PaaS 服务。不要把“开发环境可能需要重启”扩展成生产环境任意重启策略。

## 3. Web API

### 3.1 Controller 与参数注解

```java
import com.actionsoft.bpms.server.bind.annotation.Controller;
import com.actionsoft.bpms.server.bind.annotation.HandlerType;
import com.actionsoft.bpms.server.bind.annotation.Mapping;
import com.actionsoft.bpms.server.bind.annotation.Param;
import com.actionsoft.sdk.service.response.StringResponse;

@Controller(
    type = HandlerType.OPENAPI,
    apiName = "Demo API",
    desc = "API 扩展开发演示"
)
public class SayHello {

    @Mapping(value = "demo.say", desc = "返回输入字符串")
    public StringResponse say(
            @Param(value = "str1", desc = "字符串1", required = true)
            String str1) {
        StringResponse response = new StringResponse();
        response.setData(str1);
        return response;
    }
}
```

| 注解 | 属性 | 契约 |
|---|---|---|
| `@Controller` | `type` | 必填；Web API 固定为 `HandlerType.OPENAPI` |
| `@Controller` | `apiName` | 必填；服务类别名称 |
| `@Controller` | `desc` | 可选；类别说明 |
| `@Mapping` | `value` | 必填；API 名称必须全局唯一，并以 `.` 分隔命名空间，如 `org.user.create` |
| `@Mapping` | `desc` | 可选；方法说明 |
| `@Mapping` | `authInfo` | 可选；说明该 API 特定授权方式，用于引导管理员配置 CC 集成身份的资源匹配授权 |
| `@Param` | `value` | 可选；参数名，默认取方法参数名 |
| `@Param` | `required` | 可选；是否必填，默认 `true` |
| `@Param` | `desc` | 可选；参数说明、取值说明和示例 |

注解描述不能代替服务端校验。方法仍要验证空值、长度、格式、跨字段约束、业务状态和调用方权限。

### 3.2 返回类型

Web API 方法只能返回 `void` 或 `com.actionsoft.bpms.api.common.ApiResponse` 的子类，不能直接返回 `String`、`Integer` 等普通对象。原因是平台需要根据请求格式输出 JSON 或 XML。

平台在 `%AWS-HOME%/bin/lib/aws-api-common.jar` 中提供常用包装：

| 数据 | 响应类 |
|---|---|
| `String` | `StringResponse` |
| `Boolean` | `BoolResponse` |
| `Integer` | `IntResponse` |
| `Long` | `LongResponse` |
| `Map` | `MapResponse` |
| `List` | `ListMapResponse` |
| 普通对象 | `ObjectResponse` |
| `Integer[]` | `IntArrayResponse` |
| `String[]` | `StringArrayResponse` |

自定义响应继承 `ApiResponse`；需要支持 XML 时在响应类上增加 `@XmlRootElement`，提供可序列化属性的 getter/setter。`ApiResponse.errorCode` 来自 `com.actionsoft.bpms.api.common.ErrorType`；`errorCode` 非空代表业务异常。不要把堆栈、SQL、物理路径或密钥放进响应。

官方不同页面同时出现 `javax.xml.bind` 与 `jakarta.xml.bind`，SOAP/JAX-RS 示例也存在类似命名空间差异。所有 import 必须以目标平台提供的 JAR 为准，不能仅根据本文或某一历史页面选包。

```java
import com.actionsoft.bpms.api.common.ApiResponse;
import jakarta.xml.bind.annotation.XmlRootElement;

@XmlRootElement
public class CalcResponse extends ApiResponse {
    private int num1;
    private int num2;
    private int num3;

    public CalcResponse() {
    }

    public CalcResponse(int num1, int num2) {
        this.num1 = num1;
        this.num2 = num2;
        this.num3 = num1 + num2;
    }

    // getter/setter 省略
}
```

### 3.3 调用与版本路径

官方 Java 客户端为 `com.actionsoft.bpms.api.OpenApiClient`，调用时传 API 服务地址、身份策略的 `accessKey`/`secret`、响应格式、方法名和参数 Map：

```java
import java.util.HashMap;
import java.util.Map;
import com.actionsoft.bpms.api.OpenApiClient;

String apiServer = "https://example.com/portal/openapi";
String apiMethod = "demo.say";

Map<String, Object> args = new HashMap<>();
args.put("str1", "Hi, AWS PaaS!");

OpenApiClient client = new OpenApiClient(
    apiServer,
    accessKey,
    secret,
    OpenApiClient.FORMAT_JSON
);
String result = client.exec(apiMethod, args);
```

需要传文件参数时，当前平台客户端提供 `com.actionsoft.sdk.service.model.UploadFile`。它只有文件名和完整 `byte[]` 内容：

```java
UploadFile upload = new UploadFile();
upload.setName(safeFileName);
upload.setContent(fileBytes);

Map<String, Object> args = new HashMap<>();
args.put("uf", upload);

ApiResponse response = client.exec(apiMethod, args, ApiResponse.class);
```

`UploadFile` 会把文件整体放入内存，不适合大文件；构造前应限制大小、验证内容类型并规范化文件名。`apiMethod` 的参数名和响应类型来自目标 Web API 契约，例如门户用户头像接口可能还要求 UID 和裁切参数，不能根据示例猜测。即使调用本机 API，也不得把 `accessKey`、`secret` 硬编码到业务类。

官方示例同时备注 6.4.1 及后续版本可能使用 `/portal/api`。目标环境的准确入口必须从 CC 发布结果或该版本在线文档取得，不能仅根据旧示例硬编码。生产环境必须使用 HTTPS，凭据从密钥配置读取，不进入源码、URL 日志或异常信息。

## 4. RESTful API

### 4.1 服务定义

RESTful 服务是普通 POJO，使用三类注解：

- AWS 注解：类上必须有 `@Controller(type = HandlerType.RESTFUL, apiName = "...")`；`apiName` 是服务唯一 ID，也是访问地址的一部分，不能含空格等特殊字符。
- JAX-RS 注解：平台文档说明支持 JAX-RS 1.1、2.0、2.1 的主要功能；当前官方示例使用 `jakarta.ws.rs.*`。
- Swagger/OpenAPI 3 注解：例如 `@OpenAPIDefinition`、`@Operation`，用于生成在线文档和 Swagger UI 测试。

```java
import com.actionsoft.bpms.server.bind.annotation.Controller;
import com.actionsoft.bpms.server.bind.annotation.HandlerType;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;

@Controller(
    type = HandlerType.RESTFUL,
    apiName = "helloapi",
    desc = "RESTful API 示例"
)
@Path("/hello")
public class HelloResource {

    @GET
    @Path("/{name}")
    public String say(@PathParam("name") String name) {
        return "hello, " + name;
    }
}
```

目标项目若使用 `javax.ws.rs` 而不是 `jakarta.ws.rs`，应以实际依赖编译结果为准，不能在同一类中混用两套命名空间。

### 4.2 常用 JAX-RS 注解

| 注解 | 用途 |
|---|---|
| `@GET` | 查询，应该保持安全和幂等 |
| `@POST` | 创建或非幂等操作 |
| `@PUT` | 完整更新，通常应幂等 |
| `@PATCH` | 局部更新 |
| `@DELETE` | 删除资源 |
| `@HEAD` | 与 GET 类似但无响应体 |
| `@OPTIONS` | 返回资源支持的操作 |
| `@Path` | 类或方法的相对路径 |
| `@PathParam` | URL 路径参数 |
| `@QueryParam` | QueryString 参数 |
| `@FormParam` | `application/x-www-form-urlencoded` 表单参数 |
| `@HeaderParam` | 请求头参数 |
| `@MatrixParam` | 以 `;` 分隔的矩阵参数 |
| `@DefaultValue` | 参数缺失时的默认值 |
| `@Consumes` | 声明请求媒体类型 |
| `@Produces` | 声明响应媒体类型 |
| `@Multipart` | 接收上传文件，配合 `@Consumes(MediaType.MULTIPART_FORM_DATA)` |
| `@javax.inject.Singleton` | 让资源类使用单例对象；只适用于无可变请求状态、线程安全的实现 |

官方示例还使用平台 `@RequestBody` 接收 JSON 字符串。具体支持的对象映射、异常映射和 JAX-RS 功能边界必须在目标版本验证，不能假定它拥有任意 JAX-RS 实现的全部扩展能力。

### 4.3 发布、文档与测试

在 **CC 连接服务 → 发布 → HTTP API** 选择 RESTful API。发布后可配置在线文档说明；如果代码使用 Swagger 3 注解，可从发布列表进入“在线测试”，使用 Swagger UI 调用。

RESTful API 支持 HTTP Basic 认证，但身份策略仍必须在 CC 中创建并绑定。生产环境使用 HTTPS，不能用 Basic 认证替代传输加密。

### 4.4 文件上传边界

```java
@POST
@Path("/fileupload")
@Consumes(MediaType.MULTIPART_FORM_DATA)
public Response upload(
        @Multipart("file") Attachment file,
        @Multipart("remark") String remark) {
    InputStream input = file.getObject(InputStream.class);
    // 校验名称、大小、内容类型、业务权限；使用受控存储并正确关闭流。
    return Response.ok().build();
}
```

官方明确说明 RESTful multipart 上传**不是流式直传**，文件会整体临时进入内存，只适合小文件；4 GB 内存环境建议不超过 100 MB，但这只是官方示例量级，不是通用安全阈值。实际限制应更保守并经过压测。大文件使用 FTP、S3 或项目认可的对象存储/分片方案。

官方示例把客户端文件名拼到固定本地路径，并在同名时删除旧文件；这不应直接用于生产。必须防止路径穿越，使用平台 DC、BO 附件或受控对象存储，限制大小/类型，扫描恶意内容，并在 `finally`/try-with-resources 中关闭输入输出流。

### 4.5 6.3GA 的发布差异

依据：官方 6.x《封装和发布 RESTful API》《封装和发布 Web API》（RESTful 章节开头注明“仅适用于 6.3.GA 及后续版本”），以及本机 `${AWS63_HOME}` 的 JAR 实测。

| 项 | 6.3GA | 6.4GA–7.x |
|---|---|---|
| JAX-RS 命名空间 | `javax.ws.rs.*`（官方 6.3 示例） | `jakarta.ws.rs.*` |
| JAXB 命名空间 | `javax.xml.bind.annotation.XmlRootElement` | `jakarta.xml.bind.annotation.*` |
| `ApiResponse` 所在 JAR | 本机实测在 `bin/lib/aws-api-client.jar`（另见 `webserver/webapps/portal/WEB-INF/lib/aws-infrastructure-api.jar`）；未发现 `aws-api-common.jar` | 官方文档写 `%AWS-HOME%/bin/lib/aws-api-common.jar` |
| `@Controller` / `HandlerType` | 本机在 `bin/lib/aws-infrastructure-core.jar` | 同名类，JAR 名带 `7.1.GA` 版本号 |
| Web API 入口 | `/portal/openapi` | 6.4.1 起可用 `/portal/api` |
| 身份策略 | 页面把该步骤标为“适用于 6.4.1 及后续版本”，同页正文又写“不支持无身份策略调用”；6.3 现场以 CC 实际菜单为准 | 支持并强制 |
| 访控 / 流控 / 上下线 | 标注“适用于 6.4.1 及后续版本” | 支持 |
| 在线文档与在线测试 | 支持在线文档说明；Swagger 3 注解生成与“在线测试”入口需在目标环境确认 | 支持 |

补充说明：

- 6.3 的发布路径与后续版本相同：JAR 放入 `%AWS-HOME%/apps/install/<appId>/lib`，再进 **CC 连接服务 → 发布 → HTTP API**。服务 ID 仍不允许空格等特殊字符，并作为访问地址的一部分。
- 6.3 的 RESTful 示例使用平台自有 `@RequestBody` 接收 JSON 字符串，并用 `@Produces(MediaType.APPLICATION_JSON)` 声明响应类型；这两者是平台扩展，不是 JAX-RS 标准能力，别按标准实现去推断边界。
- `javax` 与 `jakarta` 不能混用。6.3 升到 7.x 时 import 需整体替换，注解、路径、参数绑定写法不变。
- 6.3 是否支持多部分表单上传、`@Multipart` 的行为，官方 6.3 页面未给出与 7.x 等价的说明，按目标环境实测。

## 5. SOAP API

### 5.1 JAX-WS 服务

SOAP 服务类是普通 POJO，使用 JAX-WS `@WebService`，方法参数用 `@WebParam`：

```java
import jakarta.jws.WebParam;
import jakarta.jws.WebService;
import com.actionsoft.sdk.service.response.StringResponse;

@WebService(serviceName = "DemoApi")
public class SayHelloSoap {

    public StringResponse say(@WebParam(name = "str1") String str1) {
        StringResponse response = new StringResponse();
        response.setData(str1);
        return response;
    }
}
```

SOAP 返回类型与 Web API 相同，使用 `ApiResponse` 子类；自定义 XML 响应类使用 `@XmlRootElement`，并保留无参构造器及 getter/setter。

同一类可同时增加 `@Controller(type = HandlerType.OPENAPI)`、`@Mapping`、`@Param` 和 JAX-WS 注解，从而同时发布 Web API 与 SOAP API。但两套协议的命名、参数、错误和兼容性都要分别测试，不能因为共用实现类就认为契约完全相同。

### 5.2 发布与策略

- JAR 放入 App `lib` 后，进入 **CC 连接服务 → 发布 → Web Service** 发布。
- 访控策略类型为“用于发布”，并勾选“可用于 Web Service”。
- 身份策略类型为 SOAP；未绑定时，调用仍必须提供平台中存在的 SOAP 身份策略，不允许无身份策略调用。
- 流控策略可选，但生产接口应根据下游能力设置合理限制。
- 使用 SoapUI 和发布的 WSDL 验证请求/响应、认证、访控与错误结构。

SOAP 响应为 XML Envelope。不要把官方示例中的 namespace 固定复制到新项目；namespace 与实际 Java 包、服务声明和发布结果相关，应以该服务 WSDL 为准。

## 6. 身份、访控与流控

### 6.1 三种策略不是一回事

| 策略 | 解决的问题 |
|---|---|
| 身份策略 | 调用者用什么凭据证明身份；发布 API 强制要求 |
| 访控策略 | 已通过认证的调用者可访问哪些 App、组织、流程、BO 或自定义资源 |
| 流控策略 | 调用频率或并发是否允许，保护平台和下游系统 |

如果发布时未绑定身份策略，官方说明调用时仍可传入平台内已有的相应身份策略；这不表示允许匿名调用。为了让契约稳定且便于轮换和审计，应为生产服务明确绑定策略。

### 6.2 访控注解

类上使用 `@PermRequire` 声明接口支持的访控范围：

```java
@PermRequire({
    RequireType.APP,
    RequireType.ORG,
    RequireType.PROCESS,
    RequireType.BO,
    RequireType.CUSTOM
})
```

| 范围 | 含义 |
|---|---|
| `RequireType.ALL` | 支持所有访控类型 |
| `RequireType.APP` | 应用范围 |
| `RequireType.ORG` | 组织范围 |
| `RequireType.PROCESS` | 流程范围 |
| `RequireType.BO` | BO 范围 |
| `RequireType.CUSTOM` | 自定义范围 |

在对应的方法参数上增加匹配注解：

| 参数注解 | 参与匹配的值 |
|---|---|
| `@PermApp` | App ID |
| `@PermBO` | BO 模型 ID 或 BO 表名 |
| `@PermTaskId` | 任务实例 ID |
| `@PermProcess` | 流程定义 ID |
| `@PermInstId` | 流程实例 ID |
| `@PermTeam` | 群组 ID |
| `@PermRole` | 角色 ID |
| `@PermUser` | 用户 UID |
| `@PermDepartment` | 部门 ID |
| `@PermCompany` | 单位 ID |
| `@PermCustom` | 英文逗号分隔的自定义值 |

注解必须标在真正携带该资源标识的参数上。例如 `@PermInstId` 只能用于流程实例 ID，不能因为某个普通字符串碰巧来自流程页面就标注。访控策略通过后，业务代码仍要检查数据归属、当前状态、字段权限和操作权限。

流控或访控未通过时，平台会返回“由于流控策略未通过，该请求被限制访问”或“由于访控策略未通过，该请求被限制访问”。客户端不能只判断 HTTP 是否成功，还要解析平台业务结果。

## 7. Web、RESTful、SOAP 与 ASLP 的差异

### 7.1 Web API 与 SOAP API

| 比较项 | Web API | SOAP API |
|---|---|---|
| 请求 | URL/HTTP 参数和平台签名协议 | SOAP Envelope |
| 响应 | JSON 或 XML | SOAP XML |
| 描述能力 | 在线 API 文档 | WSDL 对参数和响应结构描述更强 |
| 安全 | HTTPS；`access_key` + `secret` 签名摘要 | HTTPS；可按 WS-Security 使用用户名密码或 X.509 |
| 客户端 | 普通 HTTP(S) 客户端，较轻 | 需要 SOAP 协议栈，存在跨语言/版本互操作成本 |
| 性能倾向 | 封装更轻、JSON 网络开销较小 | XML 编解码和协议封装更重 |

官方页面给出旧版特定环境的压测数据：Web API 约 2137 TPS、SOAP API 约 219 TPS。该数据来自 AWS PaaS 6.1.2、固定硬件和固定示例，只能说明当时测试中 Web API 明显更轻，不能当作当前系统容量指标；项目必须在自己的版本、网络、数据库和业务逻辑下压测。

### 7.2 发布 API 与 ASLP

| 比较项 | Web/RESTful/SOAP API | ASLP（开启 HTTP） |
|---|---|---|
| 定位 | 第三方异构系统与 AWS 平台集成 | AWS App 与 App 之间互操作 |
| 常见服务 | 平台/流程引擎类 API | 应用业务类服务，例如移动端下单 |
| 身份 | 发布身份的访问凭证/私钥或 SOAP 身份，通常与 AWS 用户 Session 无关 | 常见模式基于 AWS 用户 Session，与用户会话有关；也可按 ASLP 配置其他 HTTP 鉴权 |
| 协议 | HTTP(S) / SOAP | HTTP(S) 或平台内部 ASLP 调用 |
| 结果 | JSON/XML 或 SOAP XML | JSON/XML/自定义 |
| 适用 | 异构系统集成 | 统一 AWS 用户身份的跨应用集成 |

ASLP 的实现、注册、App 依赖以及 Session/Key/RSA HTTP 调用见 [自定义服务接口](./自定义服务接口.md)。

## 8. Agent 实现检查清单

- 是否根据调用方和协议要求选择 Web、RESTful、SOAP 或 ASLP，而不是一律使用 `cmd`？
- `@Controller` 的 `HandlerType`、`apiName` 和方法/路径是否全局稳定且无特殊字符冲突？
- Web API 是否只返回 `void` 或 `ApiResponse` 子类？自定义 XML 对象是否有 `@XmlRootElement`、无参构造和 getter/setter？
- RESTful 方法的 HTTP 动词、幂等性、状态码、`Consumes/Produces` 是否与语义一致？
- 是否以目标平台依赖决定 `javax.*` 或 `jakarta.*`，没有混用？6.3GA 项目还要确认 `ApiResponse` 来自 `aws-api-client.jar`，且未依赖 6.4.1+ 才有的策略项？
- 身份策略是否明确绑定，凭据是否仅放在密钥配置中并通过 HTTPS 传输？
- `@PermXxx` 是否标注在正确的资源 ID 参数上，且业务代码继续做对象级权限校验？
- 是否配置流控、超时、幂等键、审计和下游失败策略？
- 文件上传是否限制大小、类型和文件名；大文件是否避开 REST multipart 内存路径？
- 是否测试成功、缺参、错误类型、无身份、无权限、限流、重复请求、并发、超时和服务下线？
- SOAP 客户端是否严格使用当前发布的 WSDL，而不是复制示例 namespace？
- API 破坏性变更是否发布新版本/新地址，并保留迁移期？

## 9. 官方页面

- [API 接口发布总览](https://docs.awspaas.com/7#/article/1641076879993884673?bookId=821116598361534464)
- [封装和发布 Web API](https://docs.awspaas.com/7#/article/1705414880982794241?bookId=821116598361534464)
- [封装和发布 RESTful API](https://docs.awspaas.com/7#/article/1705414934955098113?bookId=821116598361534464)
- [封装和发布 SOAP API](https://docs.awspaas.com/7#/article/1705414986687643649?bookId=821116598361534464)
- [Web API 与 SOAP API 的区别](https://docs.awspaas.com/7#/article/1705415137502232578?bookId=821116598361534464)
- [AWS API 与 AWS ASLP 的区别](https://docs.awspaas.com/7#/article/1705415190782476289?bookId=821116598361534464)

资料核对日期：2026-09-22。页面正文更新日期为 2025-08-19 至 2025-11-27。
