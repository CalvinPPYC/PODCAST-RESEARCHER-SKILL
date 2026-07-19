# Podcast Researcher v1.2 发布检查

检查日期：2026-07-18<br>
输入包 SHA-256：`ce49a004671d14b19e0f86388f2113ab33aa5f6529e3bf863d73ca53d8275569`

## 结论

**具备分享价值，可作为跨平台 Agent Skill 发布。** 核心工作流、渐进披露、脚本执行、真实失败降级、实体修复与当前事实核验都已验证。安装包内只保留 agent 执行所需文件；人类安装/使用/演示文档位于包外 README。

若计划以开源方式公开发布，仍应由作者选择并加入明确许可证；本次没有擅自替作者选择 MIT、Apache-2.0 或其他授权条款。

## 已确认的 v1.1 修复

| 修复 | 结果 |
|---|---|
| 显式调用示例移出 `SKILL.md` | 通过；安装与调用说明仅在外层 `README.md` |
| 去除自创 `URL="..." FOCUS="..."` 语法 | 通过；三端示例都使用自然语言 |
| 安装提示与 `compatibility` | 通过；开放 Agent Skills 规范允许 `compatibility` |
| `transcript_tool search` 在步骤 3 中可发现 | 通过 |
| `--dry-run` 预览 Whisper 命令 | 通过 |
| WAV 命令不再携带无效 `--audio-quality` | 通过 |

## 本轮新增修复

1. 将目录、frontmatter、标题、Codex UI 与调用名统一为 `podcast-researcher` / **Podcast Researcher**。
2. 修正“只要没有 URL 就追问”的逻辑；本地媒体或已有转录也是完整输入。
3. 给本地媒体补充直接运行 Whisper 的明确路径，消除“宣称支持但无执行步骤”的缺口。
4. `doctor` 新增 `python_version` 与 `python_ok`，不再让 Python 3.9 环境误报通过。
5. URL 默认命令不再总是下载视频；只有需要画面/烧录字幕核验时才加 `--download-video`。
6. Codex 文档明确使用 `$podcast-researcher`；Claude Code 与 Hermes 使用 `/podcast-researcher`。
7. 补齐 ingest 可能产出的 YouTube `.json3` 字幕解析，并用标准库完整解码字幕 HTML 实体。

## 测试矩阵

| 检查 | 结果 | 证据摘要 |
|---|---|---|
| 开放标准校验 | PASS | `uvx --from skills-ref agentskills validate ...` 返回 `Valid skill` |
| frontmatter/资源引用/UI 元数据 | PASS | 名称与父目录一致；description 644 字符；compatibility 254 字符；SKILL.md 196 行；本地引用均存在 |
| Python 语法 | PASS | 3 个脚本 `py_compile` 通过 |
| Python 3.9 诊断 | PASS（预期拒绝） | `doctor` 输出 `python_ok: false` 并返回非零 |
| Python 3.11 诊断 | PASS | 隔离 venv 中识别 yt-dlp、ffmpeg、Whisper，`python_ok: true` |
| dry-run | PASS | 预览 metadata、字幕、WAV、Whisper、低清视频命令；未下载 |
| 本地媒体 ASR | PASS | 对 macOS 合成语音实际运行 Whisper，生成 JSON/VTT/SRT/TSV/TXT，并成功规范化 Whisper JSON |
| 转录规范化 | PASS | 真实样本关键片段：13 segments / 319 seconds |
| 格式覆盖 | PASS | JSON、JSON3、JSONL、VTT、SRT、TSV、TXT 均完成规范化；JSON3 时间与实体检索正确 |
| 实体上下文搜索 | PASS | 命中 web search、Agents SDK、`jacket` 及相邻片段 |
| 实体修复 | PASS | 官方部署语义确认 `jacket` → `ChatKit` |
| 抽帧 | PASS | 对 2 秒合成 MP4 实际生成 2 张 320×180 JPEG |
| 真实 YouTube 获取失败路径 | PASS | 三层失败写入 manifest；未使用未经授权的 cookies；返回可执行解锁路径 |
| Codex 发现 | PASS | 隔离项目的 `codex debug prompt-input` 列出 `podcast-researcher` 及完整路径 |
| Hermes 发现 | PASS | 隔离 `HERMES_HOME` 的 `hermes skills list` 显示 local / enabled |
| Claude Code 发现 | 未做运行时测试 | 本机未安装 Claude Code；目录、命令名、自然语言参数按当前官方文档静态核对 |
| 独立 agent 前向测试 | PASS | 无对话泄漏的独立 agent 完成 22 KB 中文报告；独立复现抓取阻断、字幕降级、实体修复、当前事实核验与迁移建议 |

本地 ASR 的短合成语音输出存在明显实体误识别；该项只验证本地媒体执行链与产物格式，不把 Whisper 模型准确率当作脚本质量。误识别也再次验证了实体搜索与官方来源修复步骤的必要性。

## 规范差异说明

本机随 Codex 附带的旧 `quick_validate.py` 会拒绝 `compatibility`；但当前开放 [Agent Skills Specification](https://agentskills.io/specification) 明确允许该字段，且官方参考验证器 `agentskills validate` 已通过。Codex 当前运行时也能实际发现此 skill。因此发布以开放规范与实际客户端行为为准，同时保留这条验证器版本差异记录。

## 实践结果

精简演示见 [DEMO-REPORT.md](DEMO-REPORT.md)，无上下文泄漏的完整前向测试见 [FORWARD-TEST-REPORT.md](FORWARD-TEST-REPORT.md)。最关键的验证不是“能生成摘要”，而是：

- 公开抓取失败时没有伪造素材可用；
- 能从时间戳转录中定位并修复产品名；
- 能把 2025 年视频中的历史产品能力与 2026 年当前状态分开；
- 能用官方资料发现 Agent Builder 已弃用，从而给出与普通摘要完全不同的迁移结论。
