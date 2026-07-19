# Podcast Researcher

把播客、访谈、视频、直播回放或财报电话会，转成一份**有时间戳、可追溯、经事实核验的战略研究报告**。

Podcast Researcher 不是普通的视频总结器。它先把“讲者说了什么”和“现在可验证的事实”分开，再修复转录中的人名、公司名与产品名，逐项查证关键主张，最后输出公司图谱、产品范式、技术/商业分析、争议点与下一步实验。

当前版本：**v1.2**<br>
Skill slug：`podcast-researcher`

## 它能做什么

- 获取平台字幕、用户转录，或用 Whisper 生成带时间戳转录；
- 规范化 JSON、YouTube JSON3、JSONL、VTT、SRT、TSV、TXT；
- 搜索实体及其上下文，修复 ASR 误识别；
- 在争议时间点抽取视频帧辅助辨认；
- 建立洞察账本与公司/人物/产品实体账本；
- 用当前一手资料核验产品、技术、融资、收购、价格与公司状态；
- 明确区分“节目中的说法 / 已核验事实 / 推断 / 未证实”；
- 生成带来源链接的中文或英文战略研究报告；
- 分析产品分类、竞争格局、技术栈、数据闭环、商业模式、护城河与创业切口。

适合：深度播客研究、公司/产品图谱、访谈事实核验、AI/软件技术栈拆解、竞争研究、创业机会分析。<br>
不适合：只要几句话的简单视频摘要。

## 环境要求

- Python 3.10+
- 网络访问与网页搜索能力
- URL/字幕获取：`yt-dlp`
- 音频转录与画面抽帧：`ffmpeg`
- 本地 ASR：`openai-whisper`（提供 `whisper` 命令）

安装 Python 依赖：

```bash
python3 -m pip install yt-dlp openai-whisper
```

安装 ffmpeg：

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt-get update && sudo apt-get install -y ffmpeg
```

仅分析已有转录时，不需要 yt-dlp、ffmpeg 或 Whisper；规范化与检索脚本只使用 Python 标准库。

## 安装 Skill

解压发布包后，得到完整目录 `podcast-researcher/`。请复制**整个目录**，不要只复制 `SKILL.md`，因为工作流还依赖 `scripts/`、`references/` 与 `assets/`。

### 推荐：一份文件供 Codex、Claude Code、Hermes 共用

先把目录放到开放的 Agent Skills 用户路径：

```bash
mkdir -p "$HOME/.agents/skills"
cp -R podcast-researcher "$HOME/.agents/skills/"
```

**Codex / ChatGPT desktop** 会从 `$HOME/.agents/skills` 发现它；项目级安装可放到 `<项目>/.agents/skills/`。若技能没有立即出现，重启 Codex。

**Claude Code** 的个人目录是 `$HOME/.claude/skills/`，项目目录是 `<项目>/.claude/skills/`。Claude Code v2.1.203+ 可用符号链接共用同一份文件：

```bash
mkdir -p "$HOME/.claude/skills"
ln -s "$HOME/.agents/skills/podcast-researcher" \
  "$HOME/.claude/skills/podcast-researcher"
```

旧版 Claude Code 可直接复制目录代替符号链接。

**Hermes Agent** 可在 `~/.hermes/config.yaml` 中加入外部目录：

```yaml
skills:
  external_dirs:
    - ~/.agents/skills
```

也可以把目录直接复制到 `$HOME/.hermes/skills/`。新安装的 Hermes skill 在新会话生效；需要当前会话立即刷新时可按 Hermes 当前版本使用 `--now`。

## 验证安装

```bash
python3 "$HOME/.agents/skills/podcast-researcher/scripts/video_ingest.py" doctor
```

输出会列出 Python 版本以及 yt-dlp、ffmpeg、Whisper 的实际路径。`python_ok` 应为 `true`。随后确认客户端能看到 `podcast-researcher`：Codex 打开 Skills UI 或输入 `$`，Claude Code 输入 `/`，Hermes 运行 `hermes skills list`。

## 如何调用

所有平台都把命令后面的文字当作普通自然语言任务，不需要自创 `URL="..." FOCUS="..."` 参数语法。

### Codex CLI / IDE / ChatGPT desktop

Codex 的显式调用使用 `$skill-name`（不是 `/skill-name`）：

```text
$podcast-researcher 研究这个访谈：https://www.youtube.com/watch?v=...
重点列出所有公司，核验当前产品，并分析 AI Agent 的技术栈和创业机会。输出中文报告。
```

也可输入 `$` 选择 skill、在 CLI/IDE 使用 `/skills`，或直接用匹配描述的自然语言让 Codex 自动调用。

### Claude Code

```text
/podcast-researcher https://www.bilibili.com/video/BV...
重点分析数字员工产品范式、数据闭环和企业落地阻力。
```

### Hermes Agent

```text
/podcast-researcher https://www.youtube.com/watch?v=...
逐一核验节目提到的公司，输出竞争图谱、事实修正和三条可验证创业假设。
```

### 本地媒体或已有转录

```text
$podcast-researcher 分析 /absolute/path/interview.mp3。
这是一次双语访谈，请生成中文报告；对所有数字和产品主张做一手资料核验。
```

```text
$podcast-researcher 使用 /absolute/path/transcript.srt，不要重新跑 ASR。
重点比较产品定位、定价单位、分发方式和服务交付负担。
```

## 工作流程

1. 明确研究问题、语言、交付物与证据规则；
2. 优先使用用户转录或平台字幕，必要时才运行 ASR；
3. 规范化并抽查转录，搜索所有重要实体、数字和缩写；
4. 建立时间戳洞察账本与实体账本；
5. 按实体逐项查找官网、文档、论文、仓库、公告或监管材料；
6. 把节目发生时的事实与当前状态分开；
7. 围绕用户决策生成产品、技术、商业和竞争结论；
8. 完成实体覆盖、时间戳、来源、版权与失败项审计后交付。

## 功能演示（真实样本）

测试素材：OpenAI 官方 YouTube《Intro to Agent Builder》（5 分 30 秒）。<br>
测试日期：2026-07-18。

示例任务：

```text
研究这段产品演示：梳理 Agent Builder 的工作流与部署路径，修复转录中的产品名，
核验这些能力今天是否仍然成立，并给出开发者应该采用的迁移建议。
```

实际过程与结果：

- 公共 YouTube 抓取触发反机器人校验；ingest 脚本没有伪造成功，而是在 manifest 中记录元数据、字幕和视频三层失败，并给出“用户授权 cookies / 本地文件 / 其他转录”的解锁路径。
- 使用公开可访问的带时间戳转录继续，规范化得到 13 个用于验证流程的时间片；`search` 命令一次定位 `web search`、`Agents SDK` 和误识别词 `jacket`。
- 对照上下文和 OpenAI 官方文档，把 05:08 的 `jacket` 修复为 **ChatKit**。
- 节目中的历史事实成立：Agent Builder 当时支持可视化节点、预览、评测、发布、工作流 ID、ChatKit 与 Agents SDK 导出。
- 当前核验改变了结论：OpenAI 现已宣布弃用 Agent Builder，并计划于 **2026-11-30** 关闭；ChatKit 继续保留，现有流程应导出到 Agents SDK 或迁移到 ChatGPT Workspace Agents。

这次演示验证了 Podcast Researcher 的核心价值：它不会把旧视频当作今天的产品文档，也不会把 ASR 听错的产品名直接写进结论。

## 输出结构

默认报告包含：

- Executive answer；
- 方法、转录来源与限制；
- 带时间戳洞察；
- 公司/人物/产品实体图谱；
- 产品分类与竞争格局；
- 技术栈、数据闭环、治理与度量；
- 事实修正、矛盾与未证实主张；
- 商业模式、创业切口与可证伪假设；
- 下一步产品试用、访谈、数据集或实验；
- 搜索站点、代表性查询、成功/失败来源汇总。

## 边界与安全

- 不绕过 DRM、付费墙、登录或平台访问控制；
- 浏览器 cookies 只在公开访问失败、且用户明确授权后使用；
- 不公开完整受版权保护的逐字稿，报告以短引文和原创分析为主；
- 私有录音不会在未获授权时上传到第三方；
- 平台抓取、ASR 或浏览失败时，必须说明失败层，不把缺失证据包装成确定结论。

## 目录结构

```text
podcast-researcher/
├── SKILL.md
├── agents/openai.yaml
├── scripts/
│   ├── video_ingest.py
│   ├── transcript_tool.py
│   └── extract_frames.py
├── references/
│   ├── research-protocol.md
│   ├── transcript-quality.md
│   └── report-schema.md
└── assets/report-template.md
```

平台规范参考：[OpenAI Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Claude Code Skills](https://code.claude.com/docs/en/skills)、[Hermes Skills](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)、[Agent Skills Specification](https://agentskills.io/specification)。
