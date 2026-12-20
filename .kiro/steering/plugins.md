# 插件详情

> 插件清单与职责以 `.claude-plugin/marketplace.json` 的 `description` 与 `plugins/<name>/` 实际目录为准。本文件是阅读用的概览，若与实际不符，以 manifest 与目录为准。

## optimus-frontend — 桌面前端开发（WPF + Avalonia）

**Skills（8 个）:**
- `avalonia-code-review` — Avalonia AXAML / C# UI 代码审查
- `avalonia-deb-release` — Avalonia Linux 构建打包为 `.deb`
- `avalonia-wpf-migration` — WPF 迁移 Avalonia 评估与分阶段计划
- `mastergo-icon-expoter` — MasterGo 设计稿导出图标/背景为 WPF 资源
- `mastergo-to-wpf-components` — MasterGo 设计稿抽取可复用组件库
- `mastergo-to-wpf-page` — MasterGo 设计稿转 WPF 页面
- `svg-to-xaml-path` — SVG 转 WPF `Path` / XAML
- `wpf-code-review` — WPF 全量代码审查

**配套目录:** `skills/wpf-project-conventions/`（项目约定模板，无 `SKILL.md`，供 MasterGo skills 引用）

**内置 MCP（`.mcp.json`）:** Avalonia Docs（HTTP）、Microsoft Learn（HTTP）、MasterGo Magic（stdio，`MG_MCP_TOKEN`）。Codex 侧声明在 `.codex-mcp.json`，三项默认 `enabled: false`。

**Hooks:** `PreToolUse` review-gate（git commit 前校验 `.xaml` / `.axaml` 改动是否已审查；Claude + Codex）

---

## optimus-backend — 后端开发工具集

**Skills（3 个）:**
- `optimus-backend-dev` — 后端开发（架构设计、API 开发）
- `optimus-backend-api-connect` — API 连接和文档生成
- `csharp-code-review` — C# 代码审查

**辅助脚本:** `optimus-backend-api-connect` 下的 `fetch_swagger.py`、`fetch_feishu_doc.py`、`fetch_webpage_api.py`

**Hooks:** `PreToolUse` review-gate（git commit 前校验 `.cs` 改动是否已审查；Claude + Codex）

---

## optimus-qa — 测试 QA 工具集

**Skills（7 个）:**
- `optimus-qa-test-design` — 测试用例设计
- `optimus-qa-test-report` — 测试报告生成
- `optimus-qa-jmeter-scripts` — JMeter 性能测试脚本
- `optimus-qa-ui-scripts` — UI 自动化测试脚本
- `optimus-qa-ui-consistency-check` — UI 一致性检查
- `optimus-qa-feishu-project-sync` — 飞书测试项目同步
- `optimus-qa-feishu-project-xmind` — 飞书项目转 XMind（含 `converter.py`）

---

## optimus-prd — PRD 管理工具集

**Skills（3 个）:**
- `prd-creator` — PRD 文档创建
- `prd-optimizer` — PRD 文档优化
- `prd-reviewer` — PRD 文档审查

---

## optimus-office — Office 文档处理工具集

**Skills（6 个）:**
- `docx-writer` — Word 文档生成（含模板和脚本）
- `xlsx-editor` — Excel 编辑和报表
- `pptx-editor` — PowerPoint 演示文稿
- `pdf-creator` — PDF 文档生成
- `file-to-markdown` — 本地文件转 Markdown
- `web-to-markdown` — 网页内容抓取转 Markdown

---

## optimus-devops — DevOps 工具集

**Skills（7 个）:**
- `jenkins-build` — Jenkins CI/CD 构建触发
- `weekly-report` — 工作周报转写（四段式标准格式）
- `sync-skill-symlinks` — skill 目录符号链接同步（Claude/Kiro/Codex）
- `project-analyze` — 项目结构分析
- `commit-message-review` — Git commit message 规范审查
- `dotnet-diagnose-triage` — .NET 取证输出解读与根因定位
- `dotnet-diagnose-autopilot` — .NET 诊断素材自主分诊与交叉验证

**Agents（1 个）:** `dotnet-diagnose`（配套文档在 `agent-docs/dotnet-diagnose/`）

**Hooks（内置自动加载）:**
- `SessionStart` — 会话启动展示技巧轮播（`tips.jsonl`）
- `PreToolUse` — 提交信息门禁检查（Claude + Codex）
- `Notification` — Windows 权限提示通知（Claude-only）

**关键文件:**
- `hooks/hooks.json` / `hooks/codex-hooks.json` — Hook 配置
- `hooks/sessionstart/tips.jsonl` — 技巧库
- `hooks/sessionstart/show-tip.sh` — 轮播脚本
- `hooks/notification/permission-notify.ps1` — 通知脚本

---

## optimus-media — 音视频处理工具集

**Skills（11 个）:**
- `media-analyze` — 媒体文件信息分析
- `media-convert` — 容器格式转换
- `media-compress` — 压缩体积
- `media-trim` — 片段截取
- `media-resize` — 分辨率转换
- `media-framerate` — 帧率转换
- `media-frame-extract` — 视频截图 / 抽帧
- `media-audio-extract` — 提取音轨
- `media-audio-convert` — 音频格式转换
- `media-download` — 在线下载视频 / 音频
- `media-play` — 播放 / 预览媒体文件

**配套目录:** `skills/media-ffmpeg-common/`（ffmpeg 共享参考文档，无 `SKILL.md`）

---

## optimus-decision — 决策支持工具集

**Skills（8 个）:**
- `data-structure-selection` — 数据结构 / 容器选型
- `search-algorithm-selection` — 查找算法选型
- `sorting-algorithm-selection` — 排序算法选型
- `complexity-analysis` — 时间 / 空间复杂度分析
- `greedy-algorithm-applicability` — 贪心算法适用性判断
- `divide-and-conquer-problem-check` — 分治策略适用性判断
- `dynamic-programming-problem-solving` — 动态规划建模与状态转移
- `backtracking-algorithm-template` — 回溯算法框架设计

---

## optimus-session — 跨会话交接

**Skills（1 个）:**
- `session-handoff` — 会话结束前保存三层进度与决策，新会话恢复上下文

---

## 项目级 Skills（`.claude/skills/`，不进 marketplace）

- `add-external-skill` — 引入外部 skill / 插件
- `commit-cc-plugin` — 提交发布工作流（强制使用，替代手动 git）
- `darwin-skill` — Skill 质量评分（无 `SKILL.md`，仅承接 `results.tsv` 产物）
- `knowledge-base-maintain` — 知识库条目维护与一致性校验
- `record-tools` — 工具 / 资源调研归档到 `knowledge-base/tools/`
- `sync-cc-docs-to-youdaonote` — 官方文档翻译同步到有道云笔记
- `sync-cc-tips` — tips.jsonl 自动同步（从 Claude Code changelog 同步技巧）
- `test-locally` — 用 `--plugin-dir` 加载本仓库做本地测试

---

## 仓库定位

自定义插件仓库，提供企业级开发工具链，**同时支持 Claude Code 与 OpenAI Codex 双 harness**。

**核心原则：单一真源，两个 harness 共用。** skill 正文只在 `plugins/*/skills/*/SKILL.md` 维护一份（Agent Skills 规范 `agentskills.io`，六字段 frontmatter）；两 harness 的清单文件（`.claude-plugin/marketplace.json`、`.agents/plugins/marketplace.json` + 每插件 `.codex-plugin/plugin.json`）只是指向同一份内容的安装入口，不复制正文。

### 必要差异（唯一的分叉点）

| 方面 | Claude Code | Codex |
|---|---|---|
| 安装入口 | `/plugin marketplace add` 或手动 clone 到 `~/.claude/plugins/marketplace/` | `codex plugin marketplace add <repo>` → `codex plugin add <plugin>@optimus-plugins` |
| 提交流程 | 强制 `/commit-cc-plugin` skill | 标准 git + Conventional Commits，禁止 `--no-verify` |
| Hooks | SessionStart、Notification、PreToolUse 生效 | Codex 0.179.0+ 支持插件级 hooks（安装后需在 `/hooks` 信任）；本仓分发已验证的 PreToolUse 提交门禁 |
| 插件组件 | `.claude-plugin/plugin.json` 声明 `agents`，`.mcp.json` 自动加载 | `.codex-plugin/plugin.json` 显式声明 `mcpServers` 与 `hooks`（提交门禁用 `./hooks/codex-hooks.json`） |
| 维护型 skill 镜像目录 | `.kiro/skills/<name>` | `.agents/skills/<name>` |
| 插件标识文件 | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` + 每插件 `.codex-plugin/plugin.json` |