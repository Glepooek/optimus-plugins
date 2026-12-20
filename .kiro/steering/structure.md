# 项目结构

## 顶层目录

```
optimus-plugins/
├── .claude-plugin/          # 插件仓库元数据
│   └── marketplace.json     # 版本号、插件注册表（顶层 version 仅记录集合构成）
├── .agents/plugins/         # Codex marketplace 安装入口
├── .claude/skills/          # 项目级 Skills（不进 marketplace，仅本仓库开发用）
│   ├── commit-cc-plugin/    # 提交发布专用 Skill
│   ├── sync-cc-tips/        # tips.jsonl 自动同步 Skill
│   └── darwin-skill/        # Skill 质量评分产物目录（无 SKILL.md）
├── .kiro/                   # Kiro CLI 配置
│   ├── steering/            # 项目指导文档
│   └── skills/              # Kiro Skills（符号链接镜像）
├── .agents/skills/          # Codex Skills（符号链接镜像）
├── plugins/                 # ⭐ 9 个领域插件（核心内容）
├── external_plugins/        # 拷贝模式引入的外部插件（当前无实例）
├── knowledge-base/          # 可被 skill 检索的规范条款（index.jsonl）
├── docs/                    # 叙述性资料：specs / plans / reports / todo-list
├── .githooks/               # 十一项仓库一致性门禁与全仓单测入口
├── .github/workflows/       # CI 配置（ci.yml、actionlint.yml）
├── AGENTS.md                # Claude Code / Codex 共用项目指导文档
├── README.md                # 仓库说明
└── LICENSE                  # MIT License
```

## 插件目录规范

每个插件遵循统一目录结构：

```
plugins/{plugin-name}/
├── .claude-plugin/
│   └── plugin.json          # Claude 侧插件标识 + 版本号 + agents 声明
├── .codex-plugin/
│   └── plugin.json          # Codex 侧插件标识 + 版本号 + mcpServers + hooks
├── skills/                  # 必须 — Skill 定义
│   └── {skill-name}/
│       ├── SKILL.md         # Skill 主文件（六字段 frontmatter）
│       ├── CHANGELOG.md     # 变更日志（必须）
│       ├── evals/           # 评估用例（新增 skill 必须）
│       │   └── <case>/
│       │       └── prompt.md 或 case.yaml
│       ├── references/      # 参考文档（可选）
│       ├── scripts/         # 辅助脚本（可选）
│       ├── templates/       # 模板文件（可选）
│       └── assets/          # 资源文件（可选）
├── agents/                  # 可选 — Agent 定义（上下文隔离的独立任务）
│   └── <name>.md            # Agent 主文件（四字段 frontmatter）
├── agent-docs/              # Agent 配套文档（不放 agents/）
│   └── <name>/
│       └── CHANGELOG.md     # Agent 独立版本化
├── hooks/                   # 可选 — Hook 配置
│   ├── hooks.json           # Claude Hook 声明
│   └── codex-hooks.json     # Codex Hook 声明
├── commands/                # 可选 — Command 定义
└── .mcp.json                # 可选 — MCP 服务器声明
```

## 9 个插件一览

| 插件 | 路径 | Skills 数量 | 特殊组件 |
|------|------|-------------|----------|
| optimus-frontend | `plugins/optimus-frontend` | 8 | MCP（Avalonia Docs / Microsoft Learn / MasterGo）+ PreToolUse Hook |
| optimus-backend | `plugins/optimus-backend` | 3 | Python 辅助脚本 + PreToolUse Hook |
| optimus-qa | `plugins/optimus-qa` | 7 | 飞书项目 skills |
| optimus-prd | `plugins/optimus-prd` | 3 | — |
| optimus-office | `plugins/optimus-office` | 6 | Python / Node 脚本 |
| optimus-devops | `plugins/optimus-devops` | 7 | Hooks + Agent（`dotnet-diagnose`） |
| optimus-media | `plugins/optimus-media` | 11 | 共享参考目录 `media-ffmpeg-common` |
| optimus-decision | `plugins/optimus-decision` | 8 | — |
| optimus-session | `plugins/optimus-session` | 1 | — |

> 数量按各插件 `skills/*/SKILL.md` 统计；`optimus-frontend/skills/wpf-project-conventions/` 与 `optimus-media/skills/media-ffmpeg-common/` 是共享参考目录、没有 `SKILL.md`，不计入表内数量。

## 命名约定

- **插件目录名**：`optimus-<domain>`（不带 `-plugin` 后缀）
- **Skill 目录名**：`optimus-{domain}-{功能}` 或 `{功能名}`（较新的独立 skill）
- **文件名**：全小写，连字符分隔
- **SKILL.md frontmatter**：六字段约束，允许的键为 `name`、`description`、`license`、`compatibility`、`metadata`、`allowed-tools`（版本号写在 `metadata.version`）

## docs/ 与 knowledge-base/ 的定位划分

| 维度 | `knowledge-base/` | `docs/` |
|---|---|---|
| 内容性质 | **规范条款**（MUST/SHOULD/MAY 语气），可执行的判断依据 | **叙述性资料**：使用指南、历史决策记录、外部资料备份 |
| 消费方式 | 被 skill **编程式检索**（`index.jsonl` + `file`+`anchor` 定位单条） | 人类完整阅读，无检索单条的场景 |
| 版本化 | 有独立版本号 + CHANGELOG，条目级别管理 | 无版本号，靠文件名日期或 git history 追溯 |

**判断标准**：这份内容是否需要被某个 skill 按条检索引用作为判断依据？是 → `knowledge-base/`；仅供人类阅读理解 → `docs/`。

## 关键文件速查

| 文件 | 用途 |
|------|------|
| `.claude-plugin/marketplace.json` | 插件清单与展示元数据；顶层 `version` 仅记录集合构成 |
| `plugins/*/.claude-plugin/plugin.json` | **每插件版本真源**（与 `.codex-plugin/plugin.json` 同步同值） |
| `plugins/*/.codex-plugin/plugin.json` | Codex 标识清单 + 版本号（与 Claude 侧同步同值） |
| `.claude/skills/commit-cc-plugin/SKILL.md` | 提交发布工作流（强制使用） |
| `.claude/skills/sync-cc-tips/SKILL.md` | tips 文件同步 Skill |
| `.githooks/pre-commit` | 十一项提交门禁入口 |
| `.githooks/repository_gates.py` | 门禁检查项 catalog |
| `.github/workflows/ci.yml` | CI 配置（5 个 job；加 `actionlint.yml` 共 6 项必需检查） |
| `plugins/optimus-devops/hooks/hooks.json` | Hooks 配置入口 |
| `plugins/optimus-frontend/.mcp.json` | MCP 服务器声明 |

## 已被 gitignore 的目录

- `.claude/skills/darwin-skill/`（`results.tsv` 已 `git add -f` 入库）
- `.remember/`、`.codegraph/`、`.superpowers/`、`.playwright-cli/`、`.playwright-mcp/`
