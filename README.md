# Optimus 插件库（Claude Code / Codex CLI）

[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FGlepooek%2Foptimus-plugins%2Fmaster%2F.claude-plugin%2Fmarketplace.json&query=%24.version&label=version&color=blue)](https://github.com/Glepooek/optimus-plugins)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

企业级开发工具链插件仓库，同时支持 **Claude Code** 与 **OpenAI Codex CLI** 两个 harness。
两套 harness 共用同一份发布 skill 真源（`plugins/*/skills/*/SKILL.md`）；仅本仓维护型 skill 位于 `.claude/skills/`，并通过 `.kiro/skills/`、`.agents/skills/` 符号链接镜像分发。

## 📦 插件列表

| 插件 | 职责 |
|---|---|
| [optimus-frontend](plugins/optimus-frontend) | 桌面前端开发（WPF + Avalonia）：MasterGo 设计稿转页面与组件库、SVG 转 XAML、XAML/AXAML 代码审查、WPF 迁移 Avalonia、Linux deb 发布 |
| [optimus-backend](plugins/optimus-backend) | 后端开发：需求到实现全流程、公司服务 API 对接、C# 代码审查 |
| [optimus-qa](plugins/optimus-qa) | 测试 QA：用例设计与报告、JMeter 与 UI 自动化、设计稿一致性校验、飞书项目同步 |
| [optimus-prd](plugins/optimus-prd) | PRD 全流程：需求文档创建、优化与审查 |
| [optimus-office](plugins/optimus-office) | 文档处理：Word/Excel/PPT/PDF 生成，网页与本地文件转 Markdown |
| [optimus-devops](plugins/optimus-devops) | DevOps：Jenkins 构建、项目分析、周报转写、skill 链接同步；内置 PreToolUse（提交信息门禁）+ SessionStart（技巧轮播）+ Notification hooks |
| [optimus-media](plugins/optimus-media) | 音视频处理：分析、转码压缩、裁剪缩放、在线下载与播放预览 |
| [optimus-decision](plugins/optimus-decision) | 工程决策支持：数据结构、算法策略与复杂度分析 |
| [optimus-session](plugins/optimus-session) | 跨会话交接：保存进度、决策与恢复上下文 |

## 🔀 Claude Code / Codex 差异

| 插件 | Codex 差异 |
|---|---|
| optimus-frontend | 三个 MCP 均随 Codex 插件分发但**默认禁用**，需在 `config.toml` 按 server 启用；PreToolUse 提交门禁 Hook 在 Claude Code 与 Codex 0.179.0+ 均可用（Codex 侧配置在 `hooks/codex-hooks.json`，安装后需在 `/hooks` 信任） |
| optimus-backend | PreToolUse 提交门禁 Hook 在 Claude Code 与 Codex 0.179.0+ 均可用（Codex 侧配置在 `hooks/codex-hooks.json`，安装后需在 `/hooks` 信任） |
| optimus-devops | `dotnet-diagnose` agent 在 Codex 侧未注册，Codex 用户直接使用 `dotnet-diagnose-triage`；PreToolUse 提交信息门禁 Hook 在 Claude Code 与 Codex 0.179.0+ 均可用（安装后需在 `/hooks` 信任）；SessionStart 技巧轮播与 Notification 权限通知仅 Claude Code |

Claude marketplace 另有 3 个外部引用条目，Codex marketplace 只含 9 个本仓自建插件。Claude-only 组件的唯一登记处是 `.githooks/codex_component_exclusions.json`。

## 🔧 外部依赖

各插件除 Claude Code 内置能力外，还依赖以下外部工具/服务：

| 插件 | 关键依赖 |
|---|---|
| optimus-frontend | 自带 Avalonia Docs MCP（无需认证）与 MasterGo Magic MCP（设计稿读取，`MG_MCP_TOKEN`）、Python 3，实际迁移/构建依赖目标项目的 .NET SDK |
| optimus-backend | superpowers 插件（后端开发流程硬性依赖）、服务注册表 `api-doc-test.optimus.cn`（有本地缓存降级）、Python `requests` + `beautifulsoup4`（接口文档/网页抓取） |
| optimus-qa | JMeter（性能测试执行）、Playwright + Midscene（UI 自动化）、MasterGo MCP（由 `optimus-frontend` 提供）、飞书项目 CLI（需自行安装并授权）、Figma MCP + Chrome DevTools MCP（UI 一致性校验，需自行配置）、Python（XMind 生成） |
| optimus-prd | 无 |
| optimus-office | markitdown、Playwright CLI（网页转 Markdown）、PptxGenJS（PPT 生成）、reportlab + pypdf（PDF 生成）、pandas + openpyxl（Excel 处理）、LibreOffice（文档转换/重算）、.NET SDK + OpenXML SDK（docx-writer） |
| optimus-devops | Jenkins（需账号/API Token）、Python `requests` + `pyyaml`、Git（项目分析与周报提取提交记录） |
| optimus-media | ffmpeg/ffprobe（编解码分析与处理）、ffplay（播放预览，需图形显示环境）、yt-dlp（在线视频/音频下载） |
| optimus-decision | 无 |
| optimus-session | 无 |

## 🚀 快速开始

### Claude Code 安装与使用

**方式 1：通过 Claude Code 会话安装（推荐）**

在 Claude Code 会话中执行：

```bash
/plugin marketplace add Glepooek/optimus-plugins
```

**方式 2：手动克隆安装**

```bash
# 克隆仓库到 Claude Code marketplace 插件目录
git clone https://github.com/Glepooek/optimus-plugins ~/.claude/plugins/marketplace/optimus-plugins
```

在 Claude Code 中调用插件的 skills：

```bash
# MasterGo 设计稿转 WPF 页面
/optimus-frontend:mastergo-to-wpf-page

# 分析 WPF 迁移到 Avalonia 时应选 XPF 还是原生 Avalonia
/optimus-frontend:avalonia-wpf-migration

# 音视频压缩、分辨率转换、片段截取
/optimus-media:media-compress
/optimus-media:media-resize
/optimus-media:media-trim
```

### Codex CLI 安装与使用

仓库在 `.agents/plugins/marketplace.json` 定义了 Codex marketplace，支持 Codex CLI 安装。

**方式 1：远程添加（推荐）**

```bash
# 添加 GitHub 仓库为 marketplace（owner/repo 或 HTTPS/SSH 均可）
codex plugin marketplace add Glepooek/optimus-plugins

# 手动安装单个插件（AVAILABLE）
codex plugin add optimus-frontend@optimus-plugins

# 查看可用插件与已安装状态
codex plugin list --available --json
```

**方式 2：本地路径添加（开发调试用）**

```bash
# 从仓库根目录添加本地 marketplace
codex plugin marketplace add ./
codex plugin add optimus-frontend@optimus-plugins
```

**更新已安装的插件：**

```bash
# 刷新指定市场（远程添加的市场才有快照可刷；add 后需 upgrade 才拉到新插件）
codex plugin marketplace upgrade optimus-plugins
```

```bash
# 省略市场名 → 刷新所有已配置的 Git 市场
codex plugin marketplace upgrade
```

注意：`upgrade` 只对 Git 市场生效（远程添加的）；「方式 2」本地路径添加的市场没有可刷新的快照，无需 upgrade。

含 hooks 的插件（`optimus-backend`、`optimus-frontend`、`optimus-devops`）需要 **Codex CLI 0.179.0+**。安装后插件 hooks 默认为 `untrusted`，须在 Codex 会话内执行 `/hooks` 审核并信任，PreToolUse 提交门禁才会生效；非交互自动化仅在已自行审核时可用 `--dangerously-bypass-hook-trust`。

Codex 中可用自然语言触发，或以 `@plugin:skill` 明确调用：

```bash
# MasterGo 设计稿转 WPF 页面
@optimus-frontend:mastergo-to-wpf-page

# 评估 WPF→Avalonia 的迁移路线
@optimus-frontend:avalonia-wpf-migration

# 分析音视频编码/分辨率/码率/时长
@optimus-media:media-analyze
```

此外，本仓库维护流程类 skill（如 `commit-cc-plugin`、`test-locally`）也会通过 `.agents/skills/` 镜像暴露给 Codex。

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。
