# OpenAI《Intro to Agent Builder》研究报告：工作流、部署路径与 2026 迁移建议

> 视频：[Intro to Agent Builder](https://www.youtube.com/watch?v=44eFf-tRiSg)<br>
> 发布：2025-10-06；时长约 5 分 27 秒；演示者 Christina（OpenAI）<br>
> 研究日期：2026-07-18<br>
> 重点：还原 Agent Builder 工作流与部署路径，修正转录实体，并核验能力现状

## 执行摘要

视频展示的是一个清晰的“分类—路由—专用 Agent—富 UI—发布”范式：输入先进入 Start 节点，经分类 Agent 生成结构化 JSON，再由 if/else 路由到航班 Agent 或行程 Agent；航班分支调用 Web Search，并用交互式 widget 展示；完成后发布，通过 Agents SDK 代码或 workflow ID + ChatKit 接入产品。

但截至 2026-07-18，必须把“范式仍成立”与“原产品仍适合新建”分开：

- **工作流思想仍成立**：结构化输入输出、确定性分支、专用 Agent、工具调用、预览、富组件和服务端部署，仍是 OpenAI 当前 Agent 技术栈的有效构件。
- **Agent Builder 已不是长期平台**：OpenAI 已把它列入 Legacy APIs，并宣布 Agent Builder 与旧 Evals 产品将于 **2026-11-30** 下线。现有 hosted workflow 只在过渡期继续运行。[OpenAI AgentKit 公告更新（A级）](https://openai.com/index/introducing-agentkit/)
- **ChatKit 没有下线**：但新项目不应再把 ChatKit 直接绑定 Agent Builder workflow ID；应采用 ChatKit advanced/custom server integration，后端使用 Agents SDK 或其他 agentic service。[ChatKit 当前文档（A级）](https://developers.openai.com/api/docs/guides/chatkit)
- **迁移有两条官方路径**：代码优先、面向外部产品的工作流迁到 **Agents SDK**；以自然语言配置、团队共享和企业工具协作为主的流程迁到 **ChatGPT Workspace Agents**。OpenAI 明确提醒：导出不会转换 workflow graph，也不保证行为完全一致。[官方迁移指南（A级）](https://developers.openai.com/api/docs/guides/agent-builder/migrate-from-agent-builder)

因此，对开发者的直接建议是：**停止在 Agent Builder 上新增长期依赖，立即导出代码、冻结基准用例并双跑迁移；将 ChatKit 当作可保留的前端，将 workflow ID 当作必须消除的后端耦合。**

## 方法与限制

1. 先尝试用 `yt-dlp` 获取 YouTube 官方/自动字幕；YouTube 对当前网络返回“Sign in to confirm you’re not a bot”。随后用 `youtube-transcript-api` 尝试公开字幕接口，仍被 IP 层阻断。未使用浏览器 Cookie、代理或登录态。
2. 时间戳来自可公开索引的完整字幕副本，并以多个公开转录副本交叉核对；产品现状只用 OpenAI 官方公告、开发者文档和 Help Center 核验。字幕副本是“转录证据”，不是产品事实的最终证据。
3. 无法直接下载视频/音轨，故未进行逐帧 UI 核对或音频二次 ASR。产品名修复以语境、当前/历史官方命名和多个转录副本一致性为依据。
4. 下文把证据分为：**视频主张**、**已核验事实（A级：当前官方来源）**、**推断**、**未核验**。短引语仅用于实体修复，主体均为转述与分析。

## 一、视频工作流还原

### 1. 端到端流程

```text
Start（输入/状态）
  → Classifier Agent（输出 JSON：flight info | itinerary）
    → if/else（确定性分支）
      ├─ Flight Agent + Web Search → Flight widget
      └─ Itinerary Agent → 文本行程
  → Run Preview
  → Publish
    ├─ 导出/使用 Agents SDK 代码
    └─ workflow ID → ChatKit → 产品界面
```

这里最值得保留的设计不是可视化画布，而是把概率性决策限制在分类和生成节点，把路由、数据契约和发布边界做成显式结构。

### 2. 时间戳洞察账本

| 时间 | 视频主张/演示 | 当前核验 | 为什么重要 | 结论 |
|---|---|---|---|---|
| [00:00–00:26](https://www.youtube.com/watch?v=44eFf-tRiSg&t=0s) | Agent Builder 可用节点无代码构建，从模板或空白开始，带内置 eval，可导出代码或放进产品 | **有条件成立**：这些是 2025 产品能力，但 Agent Builder 与旧 Evals 均进入下线期 | 不能把发布时能力当作长期路线图 | 旧项目可过渡使用；新项目不应采用 |
| [00:31–00:51](https://www.youtube.com/watch?v=44eFf-tRiSg&t=31s) | 建一个旅行 Agent；Start 节点可设 input/state variables | **过渡期成立**；该抽象可映射到 SDK 请求 schema、context 和 session/state | 明确入口契约是迁移的第一步 | 保留数据契约，不保留画布依赖 |
| [00:57–01:38](https://www.youtube.com/watch?v=44eFf-tRiSg&t=57s) | 分类 Agent 输出 JSON，字段 `classification` 为 `flight info` 或 `itinerary` | **范式成立**：当前 API/SDK仍支持结构化输出；旧 Builder 节点本身将下线 | 路由应依赖可验证 schema，不应解析自由文本 | 在代码中定义 enum/schema，并对未知值失败关闭 |
| [01:39–02:00](https://www.youtube.com/watch?v=44eFf-tRiSg&t=99s) | if/else 根据分类选择专用 Agent | **成立且应保留为代码** | 确定性控制流比让模型自行“猜路由”更可测 | 用普通代码/SDK orchestration 重写条件 |
| [02:01–02:51](https://www.youtube.com/watch?v=44eFf-tRiSg&t=121s) | 航班 Agent 使用 Web Search；行程 Agent生成精简行程 | **能力成立，业务承诺需降级**：Web Search 可用，但不能保证实时票价、余票或可预订性 | 搜索结果与交易级航班数据不是一回事 | 搜索用于探索；生产航班业务接 GDS/航司 API |
| [02:52–03:15](https://www.youtube.com/watch?v=44eFf-tRiSg&t=172s) | Run Preview 展示消息经过分类和行程分支 | **思想成立**；应升级为可重复数据集、断言和 trace 检查 | 单次 demo 不是可靠性证明 | 将演示样例固化为回归测试 |
| [03:17–04:51](https://www.youtube.com/watch?v=44eFf-tRiSg&t=197s) | 用 widget 展示航班卡片，并按目的地定制背景 | **仍成立**：ChatKit widgets 与 ChatKit Studio 的 Widget Builder 仍在；生成 JSON 由后端提供 | 富 UI 与 Agent runtime 可解耦 | 保留 widget schema，迁至自有后端渲染数据 |
| [04:56–05:18](https://www.youtube.com/watch?v=44eFf-tRiSg&t=296s) | Publish 后“fully deployed”；可用 Agents SDK 或 workflow ID + ChatKit | **部分失效**：workflow ID hosted integration 仅适用于既有工作流的过渡期；ChatKit 仍可用，新项目须自建服务端 Agent | “发布”不是完整生产部署 | 迁出 hosted workflow，并补齐认证、授权、审计、扩缩容 |

## 二、转录实体修复

| 时间 | 原转录/噪声 | 修正 | 依据与置信度 |
|---|---|---|---|
| 00:15 | `built-in eval` / 部分副本为 `evals` | **Evals / evals**（语义上指内置评测能力） | OpenAI 2025 AgentKit 公告用 “Evals capabilities”；高置信 |
| 01:23 | `Jason` | **JSON** | 随后创建 `classification` property 和枚举值；高置信，非产品名但影响技术含义 |
| 01:45 | `put pars.classification classification`、`poets parsed...` 等 | **`input.output_parsed.classification`**（或 UI 中等价的 parsed-output 路径） | 分类节点输出 JSON，随后用 if/else 读取其解析字段；中高置信。因未能逐帧核对，精确变量前缀不作为可复制代码 |
| 03:24 | `widget studio` | 视频当时的 **Widget Studio**；当前官方名称为 **Widget Builder in ChatKit Studio** | 当前 ChatKit widgets 文档明确使用后者；高置信，属于命名演进而非纯 ASR 错误 |
| 05:05 | `agents SDK` | **Agents SDK** | OpenAI 官方产品名；高置信 |
| 05:08 | `Jacket` | **ChatKit** | 视频语境为把 workflow ID 嵌入产品；官方部署文档与 2025 公告均对应 ChatKit；高置信 |
| 多处 | `Open AI` | **OpenAI** | 官方品牌拼写；高置信 |
| 05:19 | `OpenAI devs` / `Openai Dubs` | **OpenAI Developers**（频道/开发者内容品牌） | 结尾订阅语境；中高置信，对技术结论无影响 |

另一个常见但不在该段转录中的命名误区是把 **Agent Builder** 与 **AgentKit** 当同义词。更准确的历史关系是：AgentKit 是 2025 年的工具组合/发布框架，Agent Builder 是其中的视觉工作流产品之一；ChatKit 是另一组件。

## 三、实体与产品地图

### 核心产品

| 产品 | 视频角色 | 2026-07-18 状态 | 层级 | 证据 | 对开发者的含义 |
|---|---|---|---|---|---|
| [Agent Builder](https://developers.openai.com/api/docs/guides/agent-builder) | 可视化设计、预览、发布多步 workflow | **Legacy；计划 2026-11-30 下线** | 设计/编排控制面 | A | 只作为迁移源，不作为新项目目的地 |
| [Agents SDK](https://developers.openai.com/api/docs/guides/agents) | 导出/自行管理的代码路径 | **当前官方代码优先路径** | runtime、编排、状态、guardrail、observability | A | 外部产品、强确定性、复杂集成首选 |
| [ChatKit](https://developers.openai.com/api/docs/guides/chatkit) | 通过 workflow ID 嵌入聊天界面 | **仍可用**；新项目应使用 custom server integration | 交互/UI 层 | A | 前端可保留，替换 Agent Builder 后端 |
| [Workspace Agents](https://help.openai.com/en/articles/20001143/) | 视频未出现；官方替代路径 | **Business/Enterprise/Edu 团队 Agent 路径** | 自然语言构建、共享、渠道、审批 | A | 内部流程和团队分发优先考虑 |
| Evals（旧产品） | Builder 的内置测试/评测 | 与 Agent Builder 一并进入下线期 | 评测控制面 | A | 迁移前导出数据集、grader 逻辑和基线 |

### 基础设施与相邻能力

| 产品/能力 | 视频角色 | 当前状态 | 证据等级 | 备注 |
|---|---|---|---|---|
| Web Search | 航班 Agent 的工具 | 当前 API 模型仍支持 Web Search | A | 不等于实时库存/交易数据源 |
| Structured Outputs / JSON | 分类器数据契约 | 当前 Responses/API 栈仍支持 | A | 对迁移最关键的稳定接口之一 |
| [ChatKit widgets](https://developers.openai.com/api/docs/guides/chatkit-widgets) | 富航班卡片 | 当前支持预制、模板修改和自定义 widget | A | Widget Builder 位于 ChatKit Studio；后端提供 JSON 与 action handling |
| workflow ID hosted integration | 低代码接入 ChatKit | 仅既有 Agent Builder workflow 的过渡方案 | A | 2026-11-30 前必须消除依赖 |
| Workspace Agents API trigger | 视频未出现；新部署入口之一 | 可异步触发，返回 `202 Accepted`，目前不返回 run ID/结果 | A | 适合 fire-and-forget/渠道型流程，不适合同步产品 API |

## 四、今天哪些能力仍然成立

| 视频能力 | 结论 | 说明 |
|---|---|---|
| 拖拽节点、模板、预览 | **暂时可用但不再战略成立** | 现有用户可在过渡期使用；产品已进入 Legacy |
| Start 输入变量与状态变量 | **抽象成立** | 在 SDK 中应显式实现 request schema、context/session 与持久化状态 |
| 分类 Agent + JSON schema | **成立** | 建议把 schema 纳入版本控制和契约测试 |
| if/else 路由 | **成立** | 最好迁成确定性代码，减少模型自由度与成本 |
| 专用 Agent / 多 Agent | **成立** | Agents SDK 当前覆盖 orchestration、handoffs、guardrails、state 等 |
| Web Search 工具 | **成立但宣传过度** | 可找网页信息，不保证实时、完整、可交易的航班数据 |
| Widget/富交互卡片 | **成立** | ChatKit widgets 保留；新架构中数据和 action 由自有后端处理 |
| 内置旧 Evals | **不适合作为长期依赖** | 与 Agent Builder 一并下线；需迁出数据集和判分逻辑 |
| Publish 即 fully deployed | **不成立/表述过度** | 生产还需要身份认证、权限、审批、密钥、审计、可观测性、SLO、回滚和事故响应 |
| workflow ID 直接放入产品 | **仅过渡期成立** | 当前文档明确限制为 existing hosted workflow；新建走 custom server ChatKit |
| 导出 Agents SDK 代码 | **成立，且是官方迁移入口** | 导出不是行为等价转换，必须重建并验证控制流、工具、权限和部署 |

## 五、迁移后的技术与数据栈

视频只展示了 happy path。生产迁移应补成下面的完整栈：

| 层 | 推荐实现 | 必做控制 |
|---|---|---|
| 交互/工作入口 | 外部产品用 ChatKit custom server；内部团队用 Workspace Agents 的 ChatGPT/Slack/schedule/API channel | 用户身份、租户隔离、速率限制 |
| 目标与策略 | Agents SDK agent instructions，或 Workspace Agent instructions + skills | 版本化 prompt、允许/禁止动作、升级路径 |
| 编排与持久状态 | 确定性代码 + Agents SDK orchestration；会话/业务状态落自有存储 | 幂等键、超时、重试、补偿、恢复点 |
| 模型/路由 | 分类用低成本模型或规则；复杂生成用合适模型 | schema 校验、fallback、预算上限 |
| 企业上下文 | File Search、数据库/RAG、MCP/自定义工具 | 来源、时效、ACL 继承、数据最小化 |
| 工具执行 | Web Search、函数工具、MCP、业务 API | 最小权限、参数校验、写操作审批 |
| UI | ChatKit + widgets | 服务端生成数据；action payload 验证，禁止客户端持有 API secret |
| 记忆 | 对话短期状态、结构化业务状态、可选长期偏好分开 | provenance、TTL、删除、冲突处理 |
| 验证/学习 | 黄金数据集、节点测试、端到端 trace 断言、线上抽样和人工复核 | 迁移前后差异阈值、回归门禁 |
| 安全治理 | guardrails + 业务授权 + human approval | PII、越权、提示注入、数据外泄、审计 |
| 运维 | trace/log/metric、成本与延迟监控 | 成功率、工具错误率、人工介入率、p95、每任务成本、回滚 |

## 六、开发者迁移建议

### 路径 A：Agents SDK（外部产品、强控制、同步响应）

适合需要自定义 API、确定性分支、低延迟响应、复杂业务系统、专属权限模型或自托管运行时的团队。

1. **立即导出**：在 Agent Builder 顶部选择 `Code → Agents SDK → TypeScript/Python`，保存完整导出、workflow ID、prompt、schema、工具配置、widget JSON 和当前版本截图。官方明确表示 2026-11-30 后不可再依赖平台访问。
2. **建立行为基线**：选取正常、歧义、越权、工具失败、空结果和超时样例，记录输出、路由、工具调用与人工判断。不要把单次 Run Preview 当基线。
3. **重建而非盲信导出**：将分类输出定义成严格 enum；把 if/else 写成普通代码；将两个专用 Agent 拆为显式定义；工具加超时、重试和错误类型。
4. **替换部署耦合**：用自己的服务端 endpoint 跑 Agents SDK；ChatKit 仅作为 UI，通过 advanced integration 连接服务端，不再创建新的 hosted workflow session。
5. **迁移 widget**：保留表现 schema；数据由服务端返回；所有 widget actions 回传后端校验。当前官方文档也要求生成 JSON/资源由后端服务。
6. **影子流量与回滚**：旧 workflow 与新 runtime 双跑，按路由一致率、任务成功率、工具成功率、p95 延迟、成本和人工介入率比较；达到门槛后逐步切流。

建议验收门槛（可按风险调整）：路由一致率 ≥99%；关键业务字段准确率 ≥99.5%；未授权写操作为 0；工具失败可恢复率 ≥95%；p95 和单任务成本不劣于旧版 20% 以上。

### 路径 B：Workspace Agents（内部团队、自然语言维护、共享渠道）

适合面向企业内部、主要由业务团队维护、需要 ChatGPT/Slack/定时运行、apps/connectors/skills 与审批的流程。

1. 把导出的 Agents SDK 代码粘贴给 Workspace Agent builder，让其辅助重建；随后人工审查生成的 instructions、tools、skills、认证和 connection permissions。
2. 对原图中的确定性 if/else 保持警惕。官方迁移指南指出，确定性很强的 workflow 可能无法忠实迁成 Workspace Agent；必要时把确定性部分封装成工具或留在外部服务。
3. 按渠道设计：ChatGPT、Slack、schedule 与 API channel 的交互期望不同。API trigger 当前只排队并返回 `202`，不返回 run ID，也不能通过 API 取回结果，因此不能直接替代同步产品后端。[Workspace Agents trigger 文档（A级）](https://developers.openai.com/workspace-agents/trigger-runs)
4. 写操作默认保留人工批准，连接器使用最小权限服务账号，并设置 action constraints；发布给组织前做数据外泄和越权测试。

### 不应选择 Workspace Agents 的情况

- 外部消费者产品需要同步 API 响应；
- 需要严格确定性、事务补偿或复杂幂等；
- 需要精细自定义网络、数据驻留或运行时；
- 需要获取每次 run 的机器可读结果并驱动下游事务。

这些场景直接选 Agents SDK/自有 runtime。

## 七、纠正、矛盾与未核验项

| 视频表述 | 证据 | 判定 | 修正解释 |
|---|---|---|---|
| “无需写任何代码” | 视频 00:08；当前 ChatKit 文档要求服务端 session、认证、前端集成 | **限定成立** | 画布原型可无代码；可靠产品部署仍需要代码和运维 |
| “all-in-one space to design, test, launch” | Agent Builder 已列为 Legacy，旧 Evals 也将下线 | **今天已失效** | 能力拆分到 Agents SDK、ChatKit、Workspace Agents 和自有测试/运行时 |
| Web Search 提供“最新航班信息” | Web Search 是网页搜索工具 | **未充分核验/业务上不安全** | 可找公开网页，不等于实时库存、票价、时区正确性或可预订性 |
| Publish 后“fully deployed” | 当前官方 ChatKit 文档要求后端 session、用户唯一标识与 secret 处理 | **宣传性过强** | 只是生成可引用版本/hosted workflow；非完整生产就绪 |
| workflow ID 可直接放入产品 | 当前 ChatKit 文档仅允许既有 hosted workflow 在过渡期使用 | **将于 2026-11-30 失效** | 新项目应以 custom server ChatKit 连接自有 Agent |
| 导出代码即可迁移 | 官方迁移文档明确“不转换图，也不保证行为不变” | **错误推断** | 导出只是起点；必须重建、测试、配置权限与部署 |
| 视频中的具体航班结果有效 | 未取得视频画面与结果详情，也未查询历史航班数据 | **未核验** | 示例仅证明 UI 流程，不证明航班事实准确 |

## 八、可执行的下一步实验

1. **48 小时资产冻结**：导出所有 Agent Builder workflow 代码、版本、prompt、schema、tool/MCP 配置、widget JSON、eval dataset 和 grader；建立依赖清单。
2. **一周迁移 spike**：只迁一个低风险 workflow，按“Start → classifier → deterministic route → specialist → tool → ChatKit widget”重建最小闭环。
3. **差分回放**：至少 200 条脱敏历史请求同时跑旧/新系统，比较路由、结构化字段、工具调用、拒绝策略、延迟和成本。
4. **失败注入**：模拟 Web Search 空结果、429、超时、恶意 prompt、错误 JSON、widget action 重放和用户越权。
5. **航班用例专测**：以真实 GDS/航司 API 作为 ground truth；Web Search 仅作为补充说明来源。指标包括航班号、日期、机场、时区、票价时效和可订性。
6. **Workspace Agents 适配试验**：若是内部流程，用同一批样例验证自然语言重建版；若确定性/结果回传不达标，立即回到 Agents SDK，不在提示词上继续堆补丁。

可证伪本报告主张的条件是：OpenAI 在 2026-11-30 前正式撤回下线决定，或发布具备长期 SLA、可直接承接既有 workflow ID 的新托管兼容层。在此之前，应按下线计划执行。

## 最终判断

这段视频仍是理解 Agent workflow 分层的好教材，但已经不是 2026 年的产品选型指南。应继承它的结构化分类、显式路由、专用 Agent、工具、预览和富 UI 思路；应抛弃对 Agent Builder 画布、旧 Evals 和 hosted workflow ID 的长期依赖。

最稳妥的目标架构是：**Agents SDK/自有服务端负责运行与治理，ChatKit 负责产品 UI；如果流程属于组织内部、自然语言维护与多渠道协作，则改用 Workspace Agents。** 迁移的关键不在“复制代码”，而在保存契约、重放行为、重建权限和验证差异。

## 搜索摘要

- **平台/站点**：YouTube 公开页面/字幕接口、OpenAI 官网、OpenAI Developers、OpenAI Help Center、OpenAI Academy、LilysAI、Glasp，以及若干公开转载页（仅用于转录交叉核对）。
- **代表性查询**：`"44eFf-tRiSg" OpenAI Agent Builder`、`"Intro to Agent Builder" transcript`、`site:developers.openai.com Agent Builder deprecation November 30 2026`、`site:developers.openai.com ChatKit workflow ID custom server`、`site:developers.openai.com Workspace Agents API trigger`。
- **搜索量**：6 组网页搜索调用；打开/核验约 10 个有用页面，其中当前产品事实主要来自 8 个 OpenAI 官方页面。
- **关键官方来源**：[AgentKit/下线公告](https://openai.com/index/introducing-agentkit/)、[Agent Builder](https://developers.openai.com/api/docs/guides/agent-builder)、[迁移指南](https://developers.openai.com/api/docs/guides/agent-builder/migrate-from-agent-builder)、[Agents SDK](https://developers.openai.com/api/docs/guides/agents)、[ChatKit](https://developers.openai.com/api/docs/guides/chatkit)、[ChatKit widgets](https://developers.openai.com/api/docs/guides/chatkit-widgets)、[Workspace Agents Help](https://help.openai.com/en/articles/20001143/)、[Workspace Agents API trigger](https://developers.openai.com/workspace-agents/trigger-runs)。
- **失败/受阻**：YouTube/`yt-dlp` 要求登录确认；`youtube-transcript-api` 被 IP 阻断；Glasp 完整转录需要登录；未获授权使用浏览器 Cookie，故没有下载视频或音频，也没有逐帧核对。
- **跳过**：未使用搜索结果摘要作为当前产品事实的最终证据；未引用营销博客来证明产品状态；未复现航班搜索结果，因为视频没有提供足够的可审计细节。
- **剩余不确定性**：视频 UI 中条件表达式的精确字段路径无法逐帧确认；演示者姓氏未由视频本体核验；示例航班的真实性未核验。这些均不影响迁移结论。
