# 技术栈

## 插件开发规范

本仓库是 Claude Code 插件仓库，同时支持 Claude Code 与 OpenAI Codex 双 harness。核心交付物为 Markdown 格式的 SKILL.md 文件和配置文件。

### 文件类型

| 类型 | 格式 | 用途 |
|------|------|------|
| Skills | Markdown (SKILL.md) | 定义 AI 能力和工作流（六字段 frontmatter） |
| Agents | Markdown (*.md) | 上下文隔离的独立任务（四字段 frontmatter） |
| Hooks | JSON (hooks.json / codex-hooks.json) + Shell/PowerShell | 会话事件自动化 |
| MCP 配置 | JSON (.mcp.json / .codex-mcp.json) | 外部 MCP 服务器声明 |
| 辅助脚本 | Python / Bash / PowerShell | Skills 和 Hooks 的实现脚本 |

### 运行环境

- **主要平台**：Windows（PowerShell / Git Bash）
- **Shell 脚本**：Bash（通过 Git Bash 运行）
- **Python 脚本**：Python 3.x（部分 QA 和后端 Skills 依赖）
- **Node.js**：npx（MCP 服务器启动依赖）

### MCP 服务器

| 服务 | 类型 | 用途 |
|------|------|------|
| Avalonia Docs | HTTP | WPF → Avalonia 迁移文档查询 |
| Microsoft Learn | HTTP | Microsoft 技术文档查询 |
| MasterGo Magic | stdio (npx) | 设计稿协作转换 |

以上三项均由 `optimus-frontend` 声明（`.mcp.json`）；Codex 侧见 `.codex-mcp.json`，默认 `enabled: false`。

### Hooks 机制

| Hook 类型 | 触发时机 | 实现 | harness |
|-----------|----------|------|---------|
| SessionStart | 会话启动 | Bash 脚本展示技巧轮播 | Claude |
| Notification | 权限提示 | PowerShell 脚本 Windows 通知 | Claude |
| PreToolUse | 工具调用前 | 提交门禁 / 代码审查门禁 | Claude + Codex |

### 依赖工具

- **Git** — 版本控制，提交遵循 Conventional Commits
- **Claude Code** — 插件宿主环境
- **Codex CLI** — OpenAI Codex 插件宿主（0.179.0+）
- **npx** — MCP 服务器按需启动
- **PowerShell** — Windows 平台 Hooks 执行
- **Git Bash** — 跨平台 Shell 脚本执行

## 本地测试命令

### 十一项提交门禁

```bash
python .githooks/run_repository_gates.py   # 任何 shell（含 PowerShell）
sh .githooks/pre-commit                    # 需 Git Bash 等 sh 环境
```

### Python 单元测试

```bash
python .githooks/run_unit_tests.py
```

### 数据文件一致性

```bash
python .claude/skills/knowledge-base-maintain/scripts/check_index.py
python .claude/skills/knowledge-base-maintain/scripts/check_refs.py
python .claude/skills/sync-cc-tips/scripts/validate_tips.py
```

### 插件本地测试

```bash
# 在仓库根目录执行
claude --plugin-dir .
```

## 双 harness 组件映射

| 组件 | Claude Code | Codex |
|------|-------------|-------|
| 插件标识 | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` |
| Marketplace | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` |
| Skills 镜像 | `.kiro/skills/` | `.agents/skills/` |
| Hooks 声明 | `hooks/hooks.json` | `hooks/codex-hooks.json` |
| MCP 声明 | `.mcp.json` 自动加载 | `.codex-plugin/plugin.json` 的 `mcpServers` 字段 |

## 规范依据来源

- Claude hook 行为语义：`knowledge-base/claude-code-hooks/`
- Codex 插件 hook 实测边界：`knowledge-base/tools/reference/codex-cli.md`
- 插件系统字段语义：`knowledge-base/claude-code-plugin-system/`
- Skill 开发规范：`.claude/rules/skill-conventions.md`
- Agent 开发规范：`.claude/rules/agent-conventions.md`
- Hook 开发规范：`.claude/rules/hook-conventions.md`
