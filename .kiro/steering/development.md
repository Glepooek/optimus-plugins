# 开发规范

## 版本管理

### 两类版本号

**功能性**——harness 据此决定要不要拉新版本，改了才生效：

- `plugins/<plugin>/.claude-plugin/plugin.json` 的 `version`（Claude 侧读）
- `plugins/<plugin>/.codex-plugin/plugin.json` 的 `version`（Codex 侧读）

这两份是**同一个事实的两个 harness 视图**，无抄录关系也无主从关系：改动插件内容后，两份在同一次改动内一起升到同一个新值，新值由本次改动的性质决定。

**描述性**——无 harness 读取，纯供人判断该产物演进到哪一步：`SKILL.md` 的 `metadata.version`（每 skill 一个）、`agent-docs/<name>/CHANGELOG.md` 的最新 `## [x.y.z]`（每 agent 一个）。

⚠️ 两类版本号**不换算、不同步、不要求任何对应关系**。一个插件有多个 skill、节奏各异，试图让它们与插件号对应是无解的。

### 三处容易写错的 `version`

⚠️ **marketplace 顶层**（`.claude-plugin/marketplace.json`）的 `version` 只记录「集合里有哪些插件」，**仅在增删插件时升**。它不在官方版本解析回退链里，harness 不用它判断插件版本——**它不是任何插件的版本来源**。

⚠️ **marketplace 的插件条目内永不写 `version`**。① 官方明确：同时写 `plugin.json` 与条目时，Claude Code **总是用 `plugin.json` 的值且不给警告**，条目里的值只会被静默忽略；② 本仓条目 `source` 均为本地相对路径，官方对这类条目会额外校验、不一致时报警告。不填则无从冲突。

⚠️ **外部引用条目**（`source` 为 `url`/`github`/`git-subdir`，如 `cangjie-skill`/`archify`/`ppt-master`）**不参与本机制**——它不在 `plugins/` 下，我们无处写、也不该代写它的 `plugin.json`；其版本按官方回退链落到已固定的 `source.sha`，精确且无需维护。

### 触发矩阵：什么改动升哪一层

核心规则：**改动物理上落在哪个分发单元内，就升那个单元的版本号；产物级版本号只在改动落在该产物内部时才升。**

| 改动的文件 | 插件 `plugin.json`（两份同步） | `SKILL.md` `metadata.version` | agent CHANGELOG | marketplace 顶层 |
|---|---|---|---|---|
| `plugins/<p>/` 内任一文件（默认行：hooks、scripts、`.mcp.json`、插件根 README 等） | ✅ | — | — | ❌ |
| ↳ 其中 `skills/<name>/` 内（**含 `evals/`**） | ✅ | ✅ | — | ❌ |
| ↳ 其中 `agents/<name>.md` 或 `agent-docs/<name>/` 内 | ✅ | — | ✅ | ❌ |
| `external_plugins/*/` 内任一文件（拷贝模式引入的外部 skill） | ✅ | — | — | ❌ |
| **新增或删除整个插件** | ✅ 新插件起 `1.0.0` | — | — | ✅ |
| **新增链接模式的外部引用条目**（source 为 url/github/git-subdir） | — 无该文件 | — | — | ✅ |
| **新增拷贝模式引入的外部插件**（`external_plugins/<name>/`） | ✅ 起始值取**上游版本号**，非 `1.0.0` | — | — | ✅ |
| marketplace 的插件 `description` / `displayName` 等展示元数据 | ❌ | — | — | ❌ |
| **只改 `plugin.json` 自身的 `version`** | ❌ | — | — | ❌ |
| 外部引用条目的 `sha` / `ref` | — 无该文件 | — | — | ❌ |
| `.claude/`、`.github/`、`docs/`、`knowledge-base/`、`AGENTS.md` | ❌ | — | — | ❌ |

### 升级幅度

各层独立判定，同一次改动在不同层的幅度**可以不同**（如给某 skill 新增一节 → 该 skill Minor，但插件只是「修改已有内容」→ 插件 Patch）：

| 层级 | Major | Minor | Patch |
|---|---|---|---|
| 插件 `plugin.json`（两份同步） | 删除/重命名用户可见功能 | 新增 skill / agent / hook / command / MCP server；**标记废弃但未删除** | 修改或修复已有内容 |
| `SKILL.md` `metadata.version` | 接口不兼容、删除用户可见功能 | 新增功能 / 章节 / 参数；**标记废弃但未删除** | 修改、修复、文档优化、重构 |
| agent CHANGELOG | 删除或重命名 agent、破坏调用契约 | 新增能力 / 章节 / 扩大适用范围；**标记废弃但未删除** | 修改已有行为、修复措辞 |
| marketplace 顶层 | 删除插件 | 新增插件 | **无对应场景** |

⚠️ **「标记废弃」升 Minor，「实际删除」才升 Major**（semver 第 7 条：「在任何公共 API 的功能被标记为弃用时」必须升 Minor）。两步通常跨多次发布：先 Minor 标废弃留过渡期，待真正移除再 Major。

⚠️ **升 Major 时 MINOR 与 PATCH 归零，升 Minor 时 PATCH 归零**（semver 第 7、8 条）——`2.4.7` 的下一个 Major 是 `3.0.0` 不是 `3.4.7`。

⚠️ **两份 `plugin.json` 的幅度必然一致**——幅度由改动的性质决定，两份记录的是同一次改动。**marketplace 顶层的 Patch 位永久停在 `0`**：它只有「新增插件 → Minor」「删除插件 → Major」两种触发。

### CHANGELOG.md

每个 Skill 目录必须有 CHANGELOG.md，提交前必须更新：

```markdown
## [版本号] - YYYY-MM-DD

### Added
- 新增的功能或章节

### Changed
- 修改的内容

### Fixed
- 修复的问题
```

## Git 提交规范

### 强制规则

- **必须使用 `commit-cc-plugin` Skill 进行提交**，禁止手动 git 工作流
- 说"提交"或"推上去"即可触发
- 遵循 Conventional Commits 格式
- 禁止 `git add -A`，必须逐文件暂存
- 禁止 `git push --force` 和 `--no-verify`
- **主干 `master` 已开启保护规则，直推会被服务端以 `GH013` 拒绝**。路径是「特性分支 → PR → CI 全绿 → squash merge」

### 提交消息格式

```
<类型>(<scope>): <简明摘要>

- <具体变更>
- <具体变更>

Co-Authored-By: <当前会话实际使用的模型名> <noreply@anthropic.com>
```

**类型**：`feat` / `fix` / `docs` / `refactor` / `chore` / `perf`

**scope 示例**：`optimus-devops`、`optimus-office`、`repo`、`sync-cc-tips`

## Skill 开发规范

### 新建 Skill

1. 在对应 `plugins/{plugin-name}/skills/` 下创建目录
2. 编写 SKILL.md（六字段 frontmatter：`name`、`description`、`license`、`compatibility`、`metadata`、`allowed-tools`；版本写在 `metadata.version`）
3. 创建 CHANGELOG.md（初始版本 `[1.0.0]`）
4. 在 `evals/<case>/` 下添加 eval case（`prompt.md` 或 `case.yaml`），由 `new-skill-eval-case` job 强制
5. 在 `.claude-plugin/marketplace.json` 中确认插件已注册
6. 提交时版本升级为 Minor

### Skill 调用规则

- 简单 Skill：`/plugin-name:skill-name`
- 复合 Skill：`/plugin-name:skill-name:substep`（当前仓库无复合 Skill）

### 跨插件约束

- 每个插件专注特定领域，无跨插件重复 Skills
- Skills 可相互引用：子 skill 用相对路径，跨插件用绝对命名空间
- 复合 Skills 只在 3+ 阶段且每阶段 >200 行时使用

## 本地测试

修改任何 skill/hook/command 后，使用 `--plugin-dir` 加载测试：

```bash
# 完整测试（在仓库根目录执行）
claude --plugin-dir .

# 单插件测试（在仓库根目录执行）
claude --plugin-dir ./plugins/optimus-devops
```

文件改动立即生效，无需重启或重装。

## 提交门禁

**六个必需检查的 job 名**——`ci.yml` 的五项（`gates-hooks`、`gates-tests`、`gates-data`、`plugin-validate`、`new-skill-eval-case`）加 `actionlint.yml` 的 `actionlint`。

**新增 skill 必须带 eval case**：`plugins/<plugin>/skills/<skill>/evals/<case>/` 下需有 `prompt.md`（或 `case.yaml`），由 `new-skill-eval-case` job 强制，**存量不回溯**。
