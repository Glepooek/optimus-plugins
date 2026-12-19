# Kiro Powers 适配设计

> 日期：2026-12-19
> 状态：**已放弃（2026-12-19）**——E1 实测失败：根 `plugin.json` 会让 Codex 丢失 frontend 的全部 MCP，用户裁决不做 power 形态，详见 `docs/superpowers/reports/2026-12-19-kiro-powers-pilot-results.md`。以下内容保留为调研与决策记录，不再作为实施依据。（原状态：待用户复审，假设已按用户回答调整：公开 GitHub 分发、仅 Kiro CLI（Windows 原生、全员 ≥ 3.9.0）、仅 `optimus-frontend`）
> 类型：第三 harness 分发入口（Claude Code / Codex / Kiro）
> 调研基线：Kiro 官方文档 `powers`（2026-11-12）、`powers/create`（2026-12-08）、`powers/installation`（2026-12-08）、`skills`（2026-12-17）、`hooks/types`、`mcp/configuration`；Agent Plugins 规范 1.1.0（agent-plugins.org）
> 与既有 spec 的关系：延续 `2026-11-28-codex-compatibility-hardening-design.md` 的「能力声明必须真实」原则；本文件不覆盖其任何结论

## 1. 背景与调研结论

### 1.1 Kiro Powers 是什么

Power 是 **Agent Plugins 开放规范**（agent-plugins.org，维护方含 Amazon、Cursor、Microsoft、OpenAI、Vercel）的一个具体消费形态，不是 Kiro 私有格式。旧的 `POWER.md` 格式仍兼容，新 power 官方推荐 `plugin.json`。

| 要点 | 事实（出处：Kiro 官方文档） |
|---|---|
| 目录结构 | 根目录 `plugin.json`（必需）+ `skills/<name>/SKILL.md` + `mcp.json` + `hooks.json`（Agent Plugins 1.1，Kiro CLI ≥ 3.9.0 的 V3 会话）+ `dev.kiro/`（Kiro 专属：`INSTRUCTIONS.md`、`steering/`） |
| 激活 | 按对话中的 `keywords` 动态激活；未激活的 power 不向上下文注入 MCP 工具定义。官方叙事：5 个 MCP server 可占 50,000+ token，约 40% 上下文 |
| 安装入口 | IDE：kiro.dev/powers 一键、`Add Custom Power` → 仓库 URL（GitHub/GitLab）或本地目录；CLI V3：`/powers install <name\|path>` 或 `kiro-cli powers install`，参数只写「目录名或本地路径」，**文档未写 URL 安装**；Web：上传目录 |
| 分发单元 | **没有 `marketplace.json` 等价物**。一个仓库可含多个 power，每个 power 一个目录；安装时 URL 可指向仓库或仓库内目录 |
| 更新 | IDE：Powers 面板 `Check for updates`，从远端刷新。**CLI 的更新方式文档未写**（E6 回收） |
| 与 skill / steering 的区别 | power = MCP + skill + 知识的可安装包，按上下文激活；skill = 可独立存在的指令包（`.kiro/skills/`、`~/.kiro/skills/`，CLI 3.7.1+ 还读 `.agents/skills/`、`~/.agents/skills/`）；steering = Kiro 专属上下文 |

### 1.2 三个 harness 的组件对照

| 组件 | Claude Code | Codex（0.172.0 实测） | Kiro Powers |
|---|---|---|---|
| 清单 | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` | **根目录 `plugin.json`**（Agent Plugins，闭合字段集） |
| 聚合入口 | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` | 无；每插件目录即一个 power |
| skills | `skills/` | `skills/` | `skills/`（同一份，无需改） |
| MCP | `.mcp.json` | 清单内 `mcpServers` → `.codex-mcp.json` | 根 `mcp.json`，`type` 必填且为 `stdio` / `streamable-http` / `sse` |
| hooks | `hooks/hooks.json`（事件多、matcher 丰富） | 插件级分发面已 removed | 根 `hooks.json`，仅 5 个事件，仅 CLI ≥ 3.9.0 V3 |
| agent | `agents` 数组 | 未观察到注册 | **无 agent 组件**（Kiro 的 custom agent 在 `.kiro/agents/`，不随 power 分发） |
| Kiro 专属 | — | — | `dev.kiro/INSTRUCTIONS.md`、`dev.kiro/steering/` |

### 1.3 对本仓的关键发现

- **F1　第三份清单。** 根 `plugin.json` 与现有 `.claude-plugin/plugin.json`、`.codex-plugin/plugin.json` 并列。三份描述同一次发布，版本必须同值（现有门禁只管两份）。
- **F2　Kiro 比规范更严。** 规范只要求 `$schema` 与 `name`；Kiro 文档要求 `version`、`description`、`author`（至少 `name`）、`keywords`。清单字段集是闭合的：Codex 清单里的 `skills`、`interface` 不能照抄。Kiro CLI ≥ 3.9.0 对「受支持字段非法」的 1.1 清单整体拒载。
- **F3　skill 零改动可装。** 本机核实：54 个 `SKILL.md` 的 `name` 全部等于目录名，frontmatter 只有六字段，最长 description 473 字符（Kiro 上限 1024）。`skills/` 下另有 2 个无 `SKILL.md` 的共享资料目录（`wpf-project-conventions`、`media-ffmpeg-common`），按规范 §7.1 不会被当成 skill，也不会报错。
- **F4　MCP 配置要改写，且 skill 正文有工具名耦合。**
  - 现有 `.mcp.json` 的 `"type": "http"` 在 Agent Plugins 里非法（须 `streamable-http`），整条 server 会被跳过。
  - 规范只认 `${PLUGIN_ROOT}`/`${PLUGIN_DATA}` 展开，其余占位符保持字面量；但 Kiro 自家文档示例用 `"${SUPABASE_URL}"` 且有「已批准环境变量」机制——MasterGo 的 `${MG_MCP_TOKEN}` 在 Kiro 是否真被展开，**未验证**（Codex 侧同类问题已实测为字面量，见 Codex spec §1）。
  - Kiro 安装时把 server 名命名空间化为 `power-<power名>-<server名>`；而 `mastergo-to-wpf-*`、`optimus-qa-ui-consistency-check` 等 skill 正文写死 Claude 风格工具 id（`mcp__getDesignSections`、`mcp__chrome_devtools__*`）。能否被 agent 语义映射，**未验证**。
- **F5　hooks 能力窄、门槛高、失败代价大。**
  - 仅 `SessionStart`、`UserPromptSubmit`、`PreToolUse`、`PostToolUse`、`Stop`；handler 为「单个可执行 token + args」，不是 shell 字符串；非 0 退出 = 失败 = 无意见（**不是**阻断，与 Claude 的 exit 2 语义相反）。
  - 阻断必须 exit 0 并在 stdout 输出 `{"decision":"deny","reason":"…"}`。`SessionStart` 只能回 `additional_context`（给模型，不是给用户看的 `systemMessage`）。
  - 无 `Notification` 对应事件；`hooks.json` 要求清单与 `mcp.json` 同为 `1.1.0`；**`hooks.json` 非法会让整个 power（含 skills 与 MCP）无法加载**；ACP 不受信工作区不加载含 hooks 的 power。
- **F6　agent 无归宿。** `dotnet-diagnose` 在 Kiro 无组件位。`dotnet-diagnose-autopilot` 的前置校验本就是「具名 agent 是否可用」硬约束，Kiro 下自然命中拒绝并导向 `dotnet-diagnose-triage`，无需改 skill。
- **F7　渠道与界面错位（由 §13 的回答暴露）。** 「公开 GitHub URL 安装」只对 IDE 成立（`Import power from a repository URL`）；而目标界面选了「只做 CLI」，CLI 文档只支持目录名或本地路径。所以 CLI 用户的实际路径是 **`git clone` 公开仓库 → `kiro-cli powers install <本地路径>`**，不是「贴 URL」。另有一个 IDE 才会踩的坑：未写分支的 URL 默认读 `main`，本仓默认分支是 `master`，IDE 用 URL 必须带 `/tree/master/`。
- **F8　跨插件 MCP 依赖（当前范围内不触发，登记备查）。** `optimus-qa` 的 skill 依赖 `mastergo-magic-mcp`，而该 server 由 `optimus-frontend` 分发。Claude 下 MCP 随已启用插件全局加载；Kiro 下 MCP 只在**该 power 被关键词激活**时才加载。本阶段只做 frontend，qa 不是 power，Kiro 用户经 skills 链接使用 qa 时需自行配置 MCP；将来 qa 也做 power 时必须重新处理。
- **F9　重复装载。** `sync-skill-symlinks` 默认 targets 含 `~/.kiro/skills/`。同一用户若既装 power 又同步 skill 链接，同名 skill 会装载两次。属 README 层面的提示，不是门禁问题。

### 1.4 现状基线

- 9 个自建插件，54 个发布 skill（backend 3、decision 8、devops 7、frontend 8、media 11、office 6、prd 3、qa 7、session 1）。
- 11 个 skill 带 `scripts/`；5 个 skill 正文引用 `Task`/子 agent；仅 `optimus-frontend` 自带 MCP（3 个 server）；3 个插件带 Claude hooks（共 5 个 handler：backend 1、frontend 1、devops 3）；1 个 agent。
- **本 spec 的实施范围只有 `optimus-frontend`（8 个 skill、3 个 MCP server、1 个 Claude hook handler、其中 5 个 skill 带 `scripts/`）**；其余 8 个插件在 Kiro 下继续走 skills 链接方案，不在本 spec 内。
- 仓库内现有 `.kiro/skills/`（7 个维护型 skill 镜像）与 `.kiro/steering/`（5 个文件）是**本仓维护自用**，不是 power，也不随任何插件分发。顺带登记（不在本 spec 处理）：`.kiro/steering/plugins.md`、`product.md` 的内容已陈旧（仍写 `optimus-fe-dev`、「8 个领域插件」）。

## 2. 目标、非目标与反目标

### 2.1 目标

- **G1**　`plugins/optimus-frontend/` 可被 Kiro CLI V3 作为一个 power 安装（`git clone` 后按本地路径），其 skills 可用，能验证的 MCP 可用；hooks 在 E5 通过后可用。
- **G2**　`SKILL.md` 仍是唯一正文真源，不为 Kiro 复制、不生成第二份正文。
- **G3**　Kiro 清单声明与 Kiro 实际可用能力一致；不可用的组件登记为 Kiro-only 排除项并写明理由。
- **G4**　机械门禁：三份清单同值版本；Kiro 清单契约（闭合字段、必填项、`$schema` 版本三方一致、MCP `type` 合法）。
- **G5**　`keywords` 的激活行为经实验验证（中英文、正反例），而不是凭直觉写。

### 2.2 非目标

- 不迁移或改动 Claude / Codex 现有清单（只新增根 `plugin.json`，并在 Phase 0 验证共存）。
- 不提交 kiro.dev 官方 registry（渠道定为「公开 GitHub」，见 §13）。
- 不把 Claude hooks 原样复制；只移植 frontend 的一个提交门禁，其余 hook 不分发（见 §7）。
- 不为 Kiro 分发 agent；不做 Kiro IDE、Web、Mobile 的验收（IDE 的 URL 安装路径仅在 README 顺带说明，不进验收）。
- 不做其余 8 个插件的 power（backend、decision、devops、media、office、prd、qa、session）。
- 不在 CI 引入 Kiro CLI：已知无零凭据的 skill/MCP 枚举面，且未验证 `kiro-cli powers install` 是否免登录（见 §9.2）。
- 不修改 skill 业务逻辑；仅当 E4 证明工具名耦合必须消除时，才做最小措辞改动。

### 2.3 反目标

- 清单写了 hooks / MCP，但 Kiro 实际不加载或加载后整包失效。
- `hooks.json` 写坏，导致整个 power 的 skills 一并消失（F5 的放大效应）。
- `keywords` 过宽，frontend 被无关任务激活，把本想省下的上下文又吃回来；或过窄，该激活时不激活。
- 为 Kiro 复制一份 skill 正文，形成第二真源。
- 三份清单各自漂移（版本、描述、能力宣称不一致）。
- `mcp.json` 里残留 `"type": "http"`，server 被静默跳过。
- README 把 CLI 安装写成「贴 URL」，而 CLI 只认本地路径；或 IDE 的 URL 漏写分支。

## 3. 已定设计原则

第 1 条沿用 Codex spec §3；第 2–4 条是 Kiro 特有的补充：

1. **单一内容真源，按 harness 能力分视图。** `plugins/*/skills/*/SKILL.md` 不动；Kiro 视图只新增清单类文件（根 `plugin.json`、必要时 `mcp.json` / `hooks.json`）。
2. **清单以 Kiro 文档为准，不以规范为准。** 规范是下限，Kiro 在其上加了必填项与「非法即整体拒载」；两者冲突时按 Kiro 实际行为，并在门禁里写明依据。
3. **保守字段集。** Phase 1 清单只用 Kiro 文档示例出现过的字段（`$schema`、`name`、`version`、`description`、`author`、`keywords`、`homepage`、`repository`、`license`）。规范 1.1.0 另有 `displayName`、`privacyPolicyUrl`、`termsOfServiceUrl`，但 1.0.0 schema 是否收录无法从文档确认，而「非法字段整体拒载」的代价高于这三个字段的收益。
4. **schema 版本按需升。** 无 hooks 的插件用 `1.0.0`（Kiro 文档示例版本，兼容面最大）；只有真正带 `hooks.json` 的插件才用 `1.1.0`，且其 `mcp.json` 必须同为 `1.1.0`。不为「统一」而把所有插件升到 1.1.0——旧版 Kiro 对未知 schema 版本是整体拒载。

## 4. 方案比较

### 4.1 要不要做：先挑战前提

本仓 skill 现在就能进 Kiro，**零改动**：`sync-skill-symlinks` 把 skill 链到 `~/.kiro/skills/` 或 `~/.agents/skills/`（Kiro CLI 3.7.1+ 读后者），MCP 手配到 `.kiro/settings/mcp.json`。所以「适配 powers」的增量价值必须说清：

| 增量 | 对本仓的真实性 |
|---|---|
| ① 按插件的安装 / 更新 / 卸载边界 | 真实，但 skills 链接方案也能做到「一键同步」 |
| ② 关键词门控：skill 描述不常驻上下文 | **待验证**。Kiro 的 skill 本身已是渐进披露（启动只载 name+description）；对 frontend 的 8 个 skill 来说，净收益取决于激活是否稳定（见 E2） |
| ③ MCP 随 power 按需加载 | **真实，且正是本次范围的理由**：frontend 是唯一带 MCP 的插件（3 个 server） |
| ④ 挂 hooks / steering | 真实但窄：hooks 仅 CLI ≥ 3.9.0 V3 且需 1.1.0 清单 |

**结论：值得做，范围收窄到 `optimus-frontend`。** 它的核心收益是③（MCP 按需加载）与①；②需 E2 验证。其余 8 个无 MCP 的插件做成 skills-only power 的增量收益主要是①②，而②未经验证，所以不做，继续推荐 skills 链接方案。若 E2 显示中文激活不稳，frontend 仍有③支撑，可通过调整关键词（或在 README 注明用英文术语触发）补救，不会推翻方案。

### 4.2 目录布局方案

| 方案 | 做法 | 优点 | 缺点 | 结论 |
|---|---|---|---|---|
| **A（推荐）** | 在选定插件（当前仅 `plugins/optimus-frontend/`）根新增 `plugin.json`（及 `mcp.json`、`hooks.json`）；clone 后以本地路径安装 | 零复制；与 Codex spec Phase 3 的「portable 根 manifest」方向一致，等于它的第一步实践；沿用现有三层门禁 | 第三份清单；根 `plugin.json` 与另两套清单共存的行为**未验证**（Codex 文档称其推荐根 `plugin.json`，存在优先级抢占风险；frontend 恰好是 Codex 侧带 MCP 的那个插件，所以 E1 直接在它上面做） | **采用**，前置 E1 |
| B | 构建一个 `dist/kiro/<name>/`，把 skill 拷过去 | 与另两个 harness 的目录完全隔离 | 复制正文，违反单一真源；需漂移门禁；符号链接因规范 §4.1「不得解析到插件根外」而不可用 | 仅作 E1 失败时的退路 |
| C | 仓库根放一个聚合 power（全部 54 个 skill） | 一次安装 | 失去按领域的关键词门控，激活粒度退化为整仓；跨插件 skill 无命名空间 | 否决 |
| D | 另开 `optimus-kiro-powers` 仓库 + CI 同步 | 隔离彻底 | 第二个真源 + 同步管道 + 版本漂移 | 否决 |

### 4.3 清单生成方式（A 内部）

- **A1（推荐）**：手写根 `plugin.json`，由门禁保证与另两份的 `name`/`version`/`author`/`license`/`homepage`/`repository` 一致。与 Codex 清单的现行做法相同，无新机制。
- **A2**：从 `.claude-plugin/plugin.json` 生成。能消灭重复，但要新增生成器 + 漂移检查，且 `keywords` 与 Kiro 专属描述仍须手写，收益不抵成本。

## 5. 根 `plugin.json` 设计

### 5.1 字段

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "optimus-frontend",
  "version": "4.1.0",
  "description": "桌面前端开发（WPF + Avalonia）：MasterGo 设计稿转页面与组件库、SVG 转 XAML、XAML/AXAML 代码审查、WPF 迁移 Avalonia 与 Linux deb 发布。内置 Avalonia Docs、Microsoft Learn MCP（MasterGo MCP 视 E3 结果）；提交前审查门禁 Hook 在 1b 之前仅 Claude Code 可用",
  "author": { "name": "optimus", "url": "https://www.optimus.cn" },
  "keywords": ["wpf", "xaml", "axaml", "avalonia", "xpf", "mastergo", "mvvm", "设计稿转页面", "设计稿", "svg to xaml", "wpf 迁移", "avalonia 迁移", "deb 打包", "dpkg-deb"],
  "homepage": "https://github.com/Glepooek/optimus-plugins",
  "repository": "https://github.com/Glepooek/optimus-plugins",
  "license": "MIT"
}
```

示例中的 `version` 只是占位：实施时取「三份清单当时的同值 + 本次升级幅度」。`设计稿`、`mvvm` 这类词是否过宽（会被 Web 设计、其他语言的 MVVM 讨论误触发），由 E2 的反例判定，不凭直觉删。

- `name` 必须等于目录名与另两份清单的 `name`（Kiro 用它标识 power，改名需用户重装）。
- `version` 与另两份**同值同改**，触发规则沿用 AGENTS.md「版本管理规则」，三份是同一事实的三个 harness 视图。
- `description` 必须如实：当 Kiro 视图不分发某组件时写明，延续 Codex spec 的诚实化要求。1b 完成后，描述里「Hook 仅 Claude Code 可用」一句相应改写。

### 5.2 `keywords` 编写规则

`keywords` 是 Kiro 唯一的激活信号，也是本设计里最依赖人工判断、最难机械校验的部分。

| 规则 | 内容 | 理由 |
|---|---|---|
| K1 | 中英文各写一套，取开发者**自己会说的词** | 本仓用户以中文提问为主；中文能否命中是 E2 的核心问题 |
| K2 | 只收领域名词、产品名、文件后缀类专有词（`wpf`、`xaml`、`axaml`、`avalonia`、`mastergo`） | 泛词会让 power 被无关任务激活 |
| K3 | 禁用泛词：`review`、`code`、`test`、`git`、`doc`、`file`、`审查`、`代码`、`测试`、`文档` | 同上；门禁维护一份小阻断清单 |
| K4 | 跨插件去重——**单 power 阶段不适用**；第二个 power 加入前，必须先补跨插件去重门禁与「有意共享」白名单（F8 就是第一个会用到它的场景） | 现在只有一个 power，写门禁是投机设计 |
| K5 | 数量 6–20 | 假设值，Kiro 未给上限；E2 之后可修正 |
| K6 | 种子取自各 skill `description` 里的触发词，但不全抄 | description 的触发词服务于 skill 级匹配，粒度比 power 级细 |

门禁只能机械校验 K3、K5 和「非空、无重复」；**K1、K2 的质量靠 E2 的正反例实验与人工评审**，不要把门禁全绿当成「激活会准」的证据。

## 6. MCP：`optimus-frontend` 的 `mcp.json`

本阶段只有 frontend 带 MCP，也只有它需要 `mcp.json`。

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
  "mcpServers": {
    "avalonia-docs":   { "type": "streamable-http", "url": "https://docs-mcp.avaloniaui.net/mcp" },
    "microsoft-learn": { "type": "streamable-http", "url": "https://learn.microsoft.com/api/mcp" },
    "mastergo-magic-mcp": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@mastergo/magic-mcp", "--url=https://mastergo.com"],
      "env": { "MG_MCP_TOKEN": "${MG_MCP_TOKEN}" }
    }
  }
}
```

- 与 Claude 的 `.mcp.json` 是**两份独立文件**（文件名也不同：`mcp.json` vs `.mcp.json`），不互相生成。
- 两个 HTTP server 无需认证，Phase 1a 随包分发。
- **MasterGo 条件分发**：只有 E3 证明 Kiro 会把 `${MG_MCP_TOKEN}` 展开为真实值，才写进 `mcp.json`；否则按 Codex spec 的先例登记为 Kiro-only 排除项（`.githooks/kiro_component_exclusions.json`），并在 README 说明。**不要为了「三个 server 都在」而写一个跑起来拿到字面量 token 的配置**——那是「不报错的失效形态」。
- 被 Kiro 命名空间化后，工具名带 `power-optimus-frontend-` 前缀；skill 正文是否需要措辞调整由 E4 决定（见 §10）。
- **CLI 的环境变量来源**：Kiro 文档写明项目 `.env` 不会被自动加载，须在启动 CLI **之前**导出变量（PowerShell：`$env:MG_MCP_TOKEN = "..."`）。README 必须写这一句；文档中的「已批准环境变量」设置项是否同样作用于 CLI 未写明，作为 E3 的回收项。
- F8 本阶段不处理：`optimus-qa` 不是 power，`mastergo` 关键词只登记在 frontend。将来 qa 也做 power 时，才需要决定关键词是否共享、或在 qa 描述里注明「MasterGo 工具由 optimus-frontend 提供」。

## 7. Hooks（Phase 1b，受 E5 约束，不阻塞 1a）

### 7.1 为什么把 hooks 拆成 1b

用户把目标界面定为「只做 CLI」且确认团队 **CLI 版本全部 ≥ 3.9.0**，所以此前担心的「IDE 对 1.1.0 清单整包拒载」与「低版本 CLI 整包拒载」都不再成立，版本下限只需在 README 声明（最低 CLI 3.9.0）。拆成 1b 的剩余理由是：

- `hooks.json` 非法会让整包（含 skills 与 MCP）失效，而本仓的 hook 协议适配尚未实测；
- 阻断语义与 Claude 相反（exit 0 + JSON，而不是 exit 2）；
- hooks 要求清单与 `mcp.json` 升到 `1.1.0`，这是 1a 本不需要的变更面。

所以 1a（skills + MCP，1.0.0 清单）先发，不被 hooks 拖累；1b 再把 frontend 升到 1.1.0。**若 E5 先于 1a 完成且通过，1a 与 1b 可合并为一个 PR**（清单直接用 1.1.0）。若 E5 显示 `shell` profile 不可靠或 `deny` 不生效，1b 搁置，hook 继续登记为 Kiro-only 排除项，README 说明可手动配置 Kiro 原生的 `.kiro/hooks/*.json`。

### 7.2 Claude hook 的 Kiro 处置

| Claude hook | Kiro 处置 | 理由 |
|---|---|---|
| frontend `PreToolUse` `review-gate.sh`（matcher `Bash`） | **移植（1b）** | 事件有对应；但 `hooks.json` 无 matcher，handler 要自己过滤 |
| backend `PreToolUse` `review-gate.sh`、devops 三个 hook | **不在本 spec 范围** | 对应插件本阶段不做 power。将来若做：devops 的 `SessionStart`（内容是「Claude Code 技巧」，且可移植的 `SessionStart` 只能回 `additional_context`，没有面向用户的展示通道）与 `Notification`（无对应事件，脚本专为 Claude Code 窗口焦点编写）应永久排除 |

### 7.3 协议适配：同一脚本、两种输出协议

不复制脚本。frontend 的 `review-gate.sh` 加一个入口参数 `--protocol agent-plugins`，默认仍是 Claude 协议，现有行为不变（backend / devops 的同类脚本将来需要时照做）：

| 方面 | Claude 协议（默认） | `--protocol agent-plugins` |
|---|---|---|
| 判定输入 | stdin 里 `tool_input.command` 的正则 | 只读 `tool_profile.input.command`（`tool_profile.name == "shell"`）；规范明言 `tool_name`/`tool_input` 是 client 私有形态，不据此判断 |
| 阻断 | `exit 2` + stderr 文案 | `exit 0` + stdout `{"decision":"deny","reason":"<同一段文案>"}` |
| 放行 / 无意见 | `exit 0`，无输出 | `exit 0`，**无任何输出**（规范：`{}` 不是合法的无意见结果） |
| 无 `tool_profile` | — | 视为无意见（fail-open）；E5 须确认 Kiro 对 `execute_bash`/`execute_pwsh` 确实发出 `shell` profile，否则门禁会静默失效 |

- 脚本现状刻意不起 JSON 解释器（Git Bash 自带环境没有 `python3`）。输出 JSON 的转义（`\`、`"`、换行）因此由脚本内一个小函数完成，并用单测 `json.loads` 回读验证，不信目测。
- `mark` 子命令与 `.git/optimus-review-marks/` 状态目录不变：同一仓库内，在 Claude 或 Kiro 里完成的审查标记互相认可。这是有意的，但要在 `hooks/README.md` 里写明。
- `hooks.json` 写在**插件根**（Agent Plugins 固定位置），与 Claude 读取的 `hooks/hooks.json` 是两个不同路径，脚本共用 `hooks/pretooluse/`：

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.1.0/hooks.schema.json",
  "hooks": {
    "PreToolUse": [
      { "command": "bash", "args": ["${PLUGIN_ROOT}/hooks/pretooluse/review-gate.sh", "--protocol", "agent-plugins"] }
    ]
  }
}
```

- `command` 是裸 `bash`，属规范允许的「外部运行时依赖」。团队平台已确认为 **Windows 原生**，所以要求 Git Bash 的 `bash` 在 `PATH` 上。⚠️ Windows 上还有一个坑：`C:\Windows\System32\bash.exe` 是 **WSL 的启动器**，若它在 `PATH` 里排在 Git Bash 前面，裸 `bash` 会进到 WSL 环境，`git`、路径和 `.git/optimus-review-marks/` 都会对不上——而且不报错，只是门禁行为不对。E5 必须确认 Kiro 实际解析到哪个 `bash`，README 要写明 `PATH` 顺序要求。
- 每次工具调用都会起一个进程（Claude 侧有 `Bash` matcher 限制，这里没有）。脚本首行必须先做廉价的 `shell` profile 判断再早退；E5 同时记录单次调用延迟。

### 7.4 1b 的门禁

新增一个独立逻辑检查（第 12 项，实现放在 `check_hook_configs.py` 内复用其扫描逻辑）：根 `hooks.json` 的事件名 ⊂ 五个可移植事件；handler 是闭合对象 `{command, args, extensions}`；`command` 是单 token（裸名或 `./` 相对路径且文件存在、不出插件根）；`args` 里只出现 `${PLUGIN_ROOT}`/`${PLUGIN_DATA}` 两种占位符；`hooks.json`、`plugin.json`、`mcp.json` 三者 `$schema` 版本同为 `1.1.0`。**因为「非法 `hooks.json` 使整包失效」，这条静态检查是唯一的自动防线**，与 Codex 的 `plugin add` 不校验组件路径是同一类处境。

## 8. 其余 Kiro 组件的处置

### 8.1 agent

`optimus-frontend` 没有 agent，本阶段无事可做。`optimus-devops` 的 `dotnet-diagnose` 在 Kiro 无组件位（Kiro 的 custom agent 是 `.kiro/agents/*.md`，frontmatter 字段与本仓 `agents/*.md` 不同，且不随 power 分发；另写一份就是第二真源），将来 devops 做 power 时再登记排除项。在此之前，Kiro 用户经 skills 链接直接使用 `dotnet-diagnose-triage`；`dotnet-diagnose-autopilot` 的「具名 agent」前置校验会按既有硬约束拒绝并导向 triage，**无需改 skill**。

### 8.2 `dev.kiro/INSTRUCTIONS.md` 与 `dev.kiro/steering/`

- `INSTRUCTIONS.md`：本阶段**不做**（没有证据表明缺它会更差）。E2 加一组对照（有 / 无）。若有收益，则用生成物（skill 名 + 一句话描述的索引）而非手写，并配漂移检查——手写一份会成为第二份描述。
- `steering/`：**不做**。规则类内容已有 skill 与 `knowledge-base/` 承载；power 的 steering 只在该 power 激活后才可见，且只有 Kiro 读。

### 8.3 Kiro 排除表 `.githooks/kiro_component_exclusions.json`

结构沿用 Codex 排除表（`plugin`、`kind`、`id`、`path`、`reason`）。**另起文件而不是给 Codex 表加 `harness` 字段**：不改动 Codex 现有契约与其单测。代价是两份表并存，Phase 3 可评估合并。该表只对「含根 `plugin.json` 的插件」生效，即当前只有 frontend。

初始条目：

| plugin | kind | id | 理由 |
|---|---|---|---|
| optimus-frontend | hook | PreToolUse | 1a 期间 hooks 尚未分发（§7.1）；**1b 落地时删除本条** |
| optimus-frontend | mcp-server | mastergo-magic-mcp | **仅当 E3 失败**：Kiro 不展开 `${MG_MCP_TOKEN}` |

## 9. 机械门禁与 CI

### 9.1 门禁

**不新增脚本。** 计数从「7 个脚本 / 10 个逻辑检查」变为「7 个脚本 / 11 个逻辑检查」（1a）与「12 个」（1b）；所有计数声明（`AGENTS.md`、`.githooks/README.md`、`repository_gates.py` 的 docstring）同一 PR 内同步，不留「十项」的残影。

门禁按「**是否含根 `plugin.json`**」圈定适用对象：含根清单的插件才适用 Kiro 契约（当前仅 frontend），其余 8 个插件的现有检查一字不改。

1. **扩展第 1 项**「每插件两份清单版本同值」→「含根 `plugin.json` 的插件，三份清单版本同值」；无根清单的插件仍是两份。判据与失效后果都没变（harness 读到不同版本号），所以是扩展而不是新项。
2. **新增第 11 项**「Kiro 清单契约」，实现在 `check_plugin_versions.py` 内（延续 Codex 契约的做法）：
   - 根 `plugin.json` 是合法 JSON，顶层键 ⊂ 保守字段集（§3 第 3 条）；根目录有 `mcp.json` / `hooks.json` 却没有根 `plugin.json`，按孤儿组件失败；
   - `$schema` ∈ {1.0.0, 1.1.0 的 `plugin.schema.json`}；必填项 `name`、`version`、`description`、`author.name`、`keywords`（非空字符串数组）齐全；
   - `name` 等于目录名，也等于另两份清单的 `name`；
   - `keywords`：无重复、数量 6–20（K5）、不含 K3 阻断清单；
   - `mcp.json`（若有）：`$schema` 版本与 `plugin.json` 一致；每个 server 的 `type` ∈ {`stdio`,`streamable-http`,`sse`}；`stdio` 的 `command` 是单 token；远端 `url` 为 HTTPS（环回地址除外）；`env` 不含 `PLUGIN_ROOT`/`PLUGIN_DATA` 键；
   - 从真实组件反推：存在 `.mcp.json` 的每个 server、`agents/*.md`、`hooks/hooks.json` 的每个事件，必须在 Kiro 视图中声明，或登记进 §8.3 排除表；组件已删除而排除项仍在，同样失败；
   - 描述诚实化（清单文案是否与实际分发的组件一致）仍是人工审查项，不参与机械判定。
3. **一次性交叉验证（非门禁）**：Phase 0 用 agent-plugins.org 公布的 1.0.0 JSON Schema 离线校验 frontend 的根 `plugin.json` 与 `mcp.json`，用来检验手写门禁有没有漏判。不进 CI：规范要求客户端加载时不得取回 schema，而本机是否有 `jsonschema` 库未确认，仓库现有门禁也全是标准库实现。

⚠️ 这些检查能拦「写歪」，拦不住「写对了但 Kiro 行为不符预期」（F4 的展开问题、E2 的激活问题）。后者只能靠 §10 的实验，别把门禁全绿当成 Kiro 下可用的证据。

### 9.2 CI

本 spec 范围内 **不新增 required job，不引入 Kiro CLI**，复用 `gates-hooks` 已跑的 catalog。理由：

- 没有已知的零凭据 skill / MCP 枚举面（Codex 的 `debug prompt-input` 在 Kiro 侧无对应物），「安装成功」不能当加载证据——这正是 Codex spec §7 反复强调的陷阱。
- `kiro-cli powers install <本地路径>` 是否免登录未知（E6）。
- 按 AGENTS.md「引入新工具前先查已有记录」：已检索 `knowledge-base/tools/`，**无 Kiro / Agent Plugins 相关条目**。若 E6 证明值得引入，先用 `record-tools` 登记再接 CI。

既有六个 required check 的 job 名不变，不需要改 ruleset。

## 10. 实验设计：把未知项变成可验证假设

以下问题**无法靠读文档确定**。本环境没有 Kiro，E1 之外的实验须由装有 Kiro CLI 的机器执行；执行前不得在任何文档里声称「Kiro 下可用」，只能声称「清单静态合规」。阈值均为**假设值**，首轮数据回收后可修订。结果统一落到 `docs/superpowers/reports/YYYY-MM-DD-kiro-powers-pilot-results.md`。所有实验都只围绕 `optimus-frontend`，界面只用 Kiro CLI V3。

执行顺序：E1 → （E2、E3、E6 可并行）→ E4 → E5。

### E1　根 `plugin.json` 与另两个 harness 共存

| 项 | 内容 |
|---|---|
| 假设 H1 | 根 `plugin.json` 不干扰 Claude Code 与 Codex 对现有清单的读取 |
| 单一变量 | `plugins/optimus-frontend/` 根目录有无 `plugin.json`。直接用 frontend：它是 Codex 侧唯一带 MCP 的插件，最能暴露「Codex 抢占根清单」的风险；改动是纯新增文件，随时可删 |
| 成功信号 | ① Claude：本机 `--plugin-dir` 加载 8 个 skill 与既有 3 个 MCP；**`plugin-validate` 只能在 PR 上跑**（上游 `validate-plugins` action，无本地等价命令），所以 E1 需要开一个草稿 PR 才算完整，且该 job 无新增告警；② Codex：`codex_smoke.py` 的 54 个 `plugin:skill` 全部可见，`avalonia-docs`、`microsoft-learn` 仍可枚举（**这是检验 Codex 是否抢占根清单的关键一步**）；③ `run_repository_gates.py` 与 `run_unit_tests.py` 仍绿 |
| 失败信号 | Codex 丢 skill 或丢 MCP；`plugin-validate` 新增告警或报错；任一门禁新增失败 |
| 回收数据 | 改动前后的 `codex_smoke.py` 输出 diff；`plugin-validate` 的 CI 日志 |
| 失败后果 | 退到方案 B（`dist/kiro/<name>/` 拷贝 + 漂移门禁，需单独 spec），或放弃 power 形态、回到 skills 链接 + 手配 MCP |
| 附带 | 用官方 1.0.0 JSON Schema 离线校验 frontend 的根清单与 `mcp.json`（§9.1 第 3 点） |

### E2　关键词激活、误激活与空闲上下文占用

| 项 | 内容 |
|---|---|
| 假设 H2 | 中文关键词能稳定激活 frontend；power 方案的空闲上下文占用低于「skills 链接 + 手配 3 个 MCP」的基线方案 |
| 单一变量 | 第一轮：`keywords` 是否含中文（其余固定）。第二轮（E2b）：有 / 无 `dev.kiro/INSTRUCTIONS.md` |
| 样本 | 正例 8（WPF / Avalonia / MasterGo / SVG→XAML 场景，中英各 4）；反例 6（无关话题，以及仅含泛词的话题，如「review 这段 React 组件」「用 MVVM 思路设计一个 Android 页面」「做一份设计稿评审的 PPT」——专门检验 `mvvm`、`设计稿` 是否过宽） |
| 观察方式 | CLI 的 `/context show`。三组读数：命中、误激活、「与 frontend 无关的提问」下，power 方案与基线方案的初始上下文 token 对比 |
| 成功信号 | 正例命中 ≥ 75%（中文单独 ≥ 3/4）；反例误激活 ≤ 1/6；空闲上下文占用低于基线方案 |
| 失败信号 | 中文命中 < 50%，或空闲占用不低于基线方案 |
| 失败后果 | 中文命中 50%–75%：调整关键词重测，最多两轮。< 50%：保留 power，README 注明「用英文术语（wpf / xaml / avalonia / mastergo）触发」，价值由 MCP 按需加载承担。空闲上下文也无收益：**放弃 power 形态**，回到 skills 链接 + 手配 MCP 文档 |
| 回收数据 | 提问 → 是否激活 → 实际调用的 skill；每组 token 读数 |

### E3　MCP 环境变量展开与 HTTP server 连通

| 项 | 内容 |
|---|---|
| 假设 H3 | Kiro 会把 `${MG_MCP_TOKEN}` 展开为真实值；`streamable-http` 的两个 server 能连上 |
| 单一变量 | `env` 值的写法（`"${VAR}"` vs 字面量）。用一次性 throwaway power（**不入仓**）：一个只回显环境变量的最小 stdio MCP server（十行自写即可）；启动 CLI **之前**设置 `MG_MCP_TOKEN=SENTINEL-123`；**不要使用真实 token** |
| 成功信号 | 回显值为 `SENTINEL-123`；`/mcp` 显示 `avalonia-docs`、`microsoft-learn` 为已连接且工具数 > 0；server 名为 `power-optimus-frontend-…` |
| 失败信号 | 回显为字面量 `${MG_MCP_TOKEN}` 或空；HTTP server 不出现 |
| 回收数据 | 回显值；`/mcp` 输出；CLI 对「未批准环境变量」是否有提示或要求配置；Windows 原生下 `npx` 能否直接启动该 stdio server（`npx` 在 Windows 是 `.cmd`，Kiro 文档对这类命令有专门的启动说明） |
| 失败后果 | MasterGo 登记为 Kiro-only 排除项（§8.3）；HTTP server 不出现则回查 `type` 写法 |

### E4　skill 正文中的 Claude 风格 MCP 工具名

| 项 | 内容 |
|---|---|
| 假设 H4 | agent 能把 `mcp__getDesignSections`、`Avalonia Docs MCP` 这类写法映射到命名空间化后的真实工具 |
| 做法 | E3 通过后，用 `avalonia-wpf-migration`（引用 Avalonia Docs MCP，无需 token）做只读调用，观察是否无提示调用到 `power-optimus-frontend-avalonia-docs-*`；若有可用的 MasterGo 沙箱再测 `mcp__getDesignSections` |
| 成功信号 | 3 次中 ≥ 2 次无需用户提示即命中正确工具 |
| 失败后果 | 在 `.claude/rules/skill-conventions.md` 新增「按能力描述 MCP 工具，不写 harness 前缀」，frontend 的存量 skill 做 Patch 级改写，并给 `check_skill_portability.py` 增一条规则（存量命中须带豁免标记，与现有机制一致）；`optimus-qa` 引用的 Figma / chrome-devtools 等 MCP 不在本阶段范围 |

### E5　hooks 协议与 Windows 解析（1b 前置）

| 项 | 内容 |
|---|---|
| 假设 H5 | 团队 CLI（全员 ≥ 3.9.0）的 V3 会话能加载 1.1.0 power 并让 `PreToolUse` 的 `deny` 生效；Kiro 对其 shell 工具发出 `shell` profile；裸 `bash` 解析到 Git Bash 而不是 WSL |
| 做法 | throwaway 1.1.0 power，`hooks.json` 只挂一个 handler：命令含 `kiro-probe` 时 `deny`，并记录每次调用耗时与自身的 `uname -a` / `which git` 输出（用来判断落在 Git Bash 还是 WSL） |
| 观察 | ① deny 理由是否呈现给 agent；② stdin 里有无 `tool_profile.name == "shell"`；③ 裸 `bash` 实际解析到哪个；④ 单次工具调用额外延迟；⑤ 记录 `kiro-cli --version`，作为 README 声明的最低版本 |
| 失败后果 | 1b 搁置，hook 继续登记为 Kiro-only 排除项，README 说明可手动配置 Kiro 原生的 `.kiro/hooks/*.json`（工作区级，不随 power 分发）。若③落在 WSL 且无法靠 `PATH` 顺序解决，同样搁置 |

### E6　Kiro CLI 的安装、更新与免登录

| 项 | 内容 |
|---|---|
| 要回答的问题 | ① 未登录的 Kiro CLI 能否执行 `kiro-cli powers install <本地路径>`；② 安装是**复制**还是**引用**该目录；③ 本地 `git pull` 后，已装 power 是自动更新、需重新 `install`，还是需先 `uninstall`；④ `/powers` 能否列出已装 power；⑤ CLI 能否直接吃 GitHub URL（文档未写，实测一次） |
| 成功信号 | ①④ 成功；②③⑤ 得到明确答案（无论好坏）——这些答案直接决定 README 的安装与更新步骤怎么写 |
| 失败后果 | ① 要求登录 → CI 永久只做静态门禁。⑤ 不支持 URL → README 的 CLI 路径就是 `git clone` + 本地路径（F7）。③ 需重装 → README 写明更新步骤。**一律按 Kiro 官方的安装流程写，不做自定义安装器**（§13.2 Q1） |
| 若全部顺利 | Phase 3 评估把「安装 + 列举」做成 CI 冒烟（须先 `record-tools` 登记） |

## 11. 版本、文档与文件范围

### 11.1 版本号

按 AGENTS.md「触发矩阵」，三份清单同值同改。幅度沿用 Codex spec §10 的先例：

| 阶段 | 插件 | 幅度 | 理由 |
|---|---|---|---|
| 1a | `optimus-frontend` | Minor | Kiro 侧新增 MCP server 声明（E3 失败则仅 2 个，幅度不变） |
| 1b | `optimus-frontend` | Minor | 新增 hook 分发 |
| 任一 | 其余 8 个插件 | 不变 | 目录内无任何文件改动 |
| 任一 | marketplace 顶层 | 不变 | 无增删插件 |

`SKILL.md` 的 `metadata.version` 不升（本阶段不改 SKILL.md）；E4 若失败而改写措辞，受影响 skill 升 Patch，不触发 darwin-skill 评分门禁。

### 11.2 文档改动

| 文件 | 改动 |
|---|---|
| `AGENTS.md` | 「两 harness」→「三 harness」；必要差异表加 Kiro 列（安装入口、提交流程同 Codex、Hooks、插件组件、清单文件）；门禁计数；写明「Kiro 视图当前仅 `optimus-frontend`」与排除表归属 |
| `README.md` | 新增 Kiro 安装段，按 E6 的结论写：CLI 路径为 `git clone` + `kiro-cli powers install <本地路径>`（F7）及更新步骤；MasterGo 的 `MG_MCP_TOKEN` 须在启动 CLI 前设置（§6）；F9 重复装载提示；IDE 用户可用带 `/tree/master/` 的 URL（顺带说明，不进验收）；能力矩阵加 Kiro 列 |
| `.githooks/README.md`、`repository_gates.py` | 第 1 项扩展、新增第 11 项的「这个错误不拦会怎样」；计数同步 |
| `.claude/rules/skill-conventions.md` | 「跨 harness 可移植性」节补 Kiro；E4 失败时增加 MCP 工具名条款 |
| `.claude/rules/hook-conventions.md` | 1b：补「Kiro 根 `hooks.json` 与 `--protocol` 约定」 |
| `knowledge-base/tools/` | 用 `record-tools` 登记 Agent Plugins 规范与 Kiro CLI，写入已验证行为（无 marketplace 清单；CLI 只认本地路径；hook 失败 = 无意见；无效 `hooks.json` 整包失效） |
| `.kiro/steering/*`（陈旧） | **本 spec 不动**，仅登记，另行处理 |

### 11.3 文件级改动范围

| 范围 | 阶段 | 改动 |
|---|---|---|
| `plugins/optimus-frontend/plugin.json`（新增） | 1a | 根清单 |
| `plugins/optimus-frontend/mcp.json`（新增） | 1a | §6 |
| `plugins/optimus-frontend/.claude-plugin/plugin.json`、`.codex-plugin/plugin.json` | 1a、1b | 仅升版本，与根清单同值 |
| `.githooks/check_plugin_versions.py` + 单测 | 1a | 第 1 项扩展、第 11 项 |
| `.githooks/kiro_component_exclusions.json`（新增） | 1a | §8.3 |
| `.githooks/repository_gates.py`、`README.md` | 1a | 计数与说明 |
| `AGENTS.md`、`README.md`、`.claude/rules/*`、`knowledge-base/tools/` | 1a | §11.2 |
| `plugins/optimus-frontend/hooks/pretooluse/review-gate.sh` + 单测 | 1b | `--protocol agent-plugins` |
| `plugins/optimus-frontend/hooks.json`（根，新增） | 1b | §7.3 |
| `plugins/optimus-frontend/plugin.json`、`mcp.json` | 1b | `$schema` 升 1.1.0 |
| `.githooks/check_hook_configs.py` + 单测 | 1b | 第 12 项 |

## 12. 实施分期、风险与验收

### 12.1 分期

| 阶段 | 内容 | 进入条件 |
|---|---|---|
| **Phase 0　实验** | 试点分支上给 frontend 加根清单与 `mcp.json`，跑 E1、E3、E6，再跑 E2、E4；E5 可与之并行 | §13 三个事实问题已确认（见 §13.2） |
| **Phase 1a　skills + MCP** | frontend 根 `plugin.json`、`mcp.json`、排除表、第 1 项扩展与第 11 项门禁、README / AGENTS 更新 | E1 通过；E3 结果决定 MasterGo；E6 结论决定 README 安装步骤；E2 失败则按 E2「失败后果」处理 |
| **Phase 1b　hooks** | frontend `review-gate.sh` 的 `--protocol agent-plugins`、根 `hooks.json`、第 12 项门禁、schema 升 1.1.0；E5 先于 1a 通过时与 1a 合并为一个 PR | E5 通过（含 Windows 下 `bash` 解析正确） |
| **Phase 2　其余 8 个插件** | **不在本 spec 内**，另立 spec | frontend 实测价值被证实，且有人提出需求 |
| **Phase 3　后续 pilot** | ① `dev.kiro/INSTRUCTIONS.md`（E2b 有收益才做）② Kiro CLI 冒烟（E6 通过才做）③ 把三份清单收敛为「根 `plugin.json` + 薄兼容层」，与 Codex spec Phase 3 第 1 条合并评估 ④ 若渠道改为官方 registry，再另立 spec | 各自独立，不阻塞 1a |

Phase 0 的试点改动不带版本升级与文档更新，用完即弃或并入 1a。1a、1b 各一个原子 PR，走「特性分支 → PR → CI 全绿 → squash merge」。

### 12.2 风险与回滚

| # | 风险 | 缓解 / 回滚 |
|---|---|---|
| R1 | 根 `plugin.json` 被 Codex 抢占，导致 skill 或 MCP 丢失 | E1 + `codex_smoke.py`；纯新增文件，`git revert` 无副作用 |
| R2 | `plugin-validate` 对根清单告警 | E1 开草稿 PR 验证 |
| R3 | `keywords` 过宽或过窄 | E2；门禁只兜 K3/K5，质量靠实验 |
| R4 | `${MG_MCP_TOKEN}` 不被展开，server 拿到字面量 | E3；失败则登记排除项，不发布错误配置 |
| R5 | skill 内 MCP 工具名与命名空间不符 | E4 |
| R6 | `hooks.json` 要求 1.1.0 清单；若有人用低于 3.9.0 的 CLI，整包拒载 | 团队已确认全员 ≥ 3.9.0，风险降为「新成员装旧 CLI」；README 声明最低 CLI 3.9.0（版本号以 E5 实测为准）；1b 仍单独 PR |
| R7 | `hooks.json` 写坏，整包失效 | 第 12 项门禁是唯一自动防线；1b 单独 PR 可整体回滚 |
| R8 | 三份清单漂移 | 第 1 项扩展 + 第 11 项 |
| R9 | Kiro 文档变化快，部分行为按版本号划分 | 本 spec 写明调研基线；实施前复核各页「Last updated」；门禁里的 Kiro 判据（字段集、K3 清单）集中放一处常量并注明引用的 spec 章节 |
| R10 | README 把 CLI 安装写成「贴 URL」，或 IDE 的 URL 漏分支 | F7；E6 的⑤给出实测结论后才写 |
| R11 | 同名 skill 重复装载 | README 提示二选一（F9） |
| R12 | 更新方式不明，用户 `git pull` 后仍在用旧版 | E6 的③；README 写明更新步骤 |
| R13 | 实验无法在当前环境运行 | 明确分工：E1 本机可跑，E2–E6 需用户执行；未验证前只声称「静态合规」 |
| R14 | Windows 上裸 `bash` 解析到 `System32\bash.exe`（WSL 启动器），门禁在错误环境里运行且不报错 | E5 的③；README 写明 `PATH` 中 Git Bash 须在其前；若无法保证则 1b 搁置 |

回滚用 `git revert`；已发布的版本号不回退，按新的 Patch 前进。

### 12.3 验收标准

**静态**

- `optimus-frontend` 有根 `plugin.json`，与另两份清单的 `name`、`version` 逐项一致；
- `keywords` 满足 K3/K5；
- `optimus-frontend/mcp.json` 无 `"type": "http"`，`type` 全部合法；
- Kiro 排除表与真实组件逐项对得上，无陈旧项；
- README 的 CLI 安装步骤与 E6 的实测结论一致；若写了 IDE 的 URL 安装，URL 含 `/tree/master/`；
- 全仓「十项」「10 个逻辑检查」等计数声明已同步为新数字，无残留。

**自动**

- `python .githooks/run_repository_gates.py` 退出码 0；
- `python .githooks/run_unit_tests.py` 全部通过；
- 三项数据一致性检查通过；
- `CODEX_HOME=<临时目录> python .githooks/codex_smoke.py .`：54 个 skill 与既有 MCP 枚举**与基线一致**（E1 的回归项）；
- PR 上既有六个 required check 全绿，job 名无变化。

**人工 Kiro 验收（须在装有 Kiro CLI 的机器上）**

- 按 README 步骤安装 `optimus-frontend`：中文与英文提问均能激活，skill 可调用；
- `/mcp` 可见 2 个（或 3 个）server，名称带 `power-optimus-frontend-` 前缀；
- 按 README 的更新步骤更新一次，能确认拿到新版；
- 1b 落地后：在 staged 有 `.xaml` 改动且未审查时，`git commit` 被门禁拦下并给出理由。

## 13. 调整记录与已确认事项

### 13.1 调整记录

你对三条默认假设做了调整，对 spec 的影响如下：

| 项 | 原默认 | 你的选择 | 对 spec 的影响 |
|---|---|---|---|
| 分发渠道 | 内部使用 | **公开 GitHub URL** | 不提交 registry，README 面向外部读者；**但 CLI 文档只支持本地路径，不支持 URL**（F7），所以 CLI 用户实际是「公开仓库 clone → 本地路径安装」。URL 安装只对 IDE 成立 |
| 目标界面 | IDE + CLI | **只做 CLI** | 去掉所有 IDE 验收；hooks 的「IDE 整包拒载 1.1.0」风险消失；hooks 从 Phase 2 提前为 1b |
| 范围 | 试点后铺开 9 个 | **只做 optimus-frontend** | 实验、门禁、排除表、版本、文件范围全部收窄到 frontend；删除 K4 与 `shared_keywords`、F8 的处理、`optimus-decision` 试点；其余 8 个插件目录零改动 |

### 13.2 已确认的三个事实问题

| # | 问题 | 你的回答 | 落到 spec 的处理 |
|---|---|---|---|
| Q1 | 分发与更新方式 | 「安装 kiro powers 规范处理」——我理解为：**按 Kiro 官方的 powers 安装流程来，不做自定义安装器** | README 只写 Kiro 官方文档支持的路径：CLI 用 `git clone` + `kiro-cli powers install <本地路径>`；IDE 用「Import power from a repository URL」（带 `/tree/master/`）。更新步骤以 E6 的实测结论为准。**验收仍只覆盖 CLI**（目标界面未变），IDE 路径只写进 README、不验收 |
| Q2 | CLI 运行平台 | **Windows 原生** | 1b 的 hook 用裸 `bash`，要求 Git Bash 在 `PATH` 上；新增风险 R14（`System32\bash.exe` 是 WSL 启动器，可能抢先解析）与 E5 的③；MasterGo 的 `npx` 在 E3 里验证 Windows 原生启动；README 的环境变量示例用 PowerShell 语法 |
| Q3 | CLI 版本现状 | **全员 ≥ 3.9.0** | 删除「抬高版本下限」的决策点（§7.1、R6）；README 声明最低 CLI 版本；E5 先于 1a 通过时，1a 与 1b 可合并 |

⚠️ Q1 的回答有一处我是**按理解处理**的：如果你的本意是别的（例如「按 Kiro 的 `POWER.md` 旧格式安装」，或「要把安装步骤做成官方 registry 的一键安装」），告诉我，§11.2 的 README 一行与 E6 要相应改。

## 14. 参考依据

- Kiro Powers 概览：<https://kiro.dev/docs/powers/>
- 创建 powers：<https://kiro.dev/docs/powers/create/>
- 安装 powers：<https://kiro.dev/docs/powers/installation/>
- Agent Skills（Kiro）：<https://kiro.dev/docs/skills/>
- Hooks 类型（Kiro 原生）：<https://kiro.dev/docs/hooks/types/>
- MCP 配置（Kiro）：<https://kiro.dev/docs/mcp/configuration/>
- Agent Plugins 规范 1.1.0：<https://agent-plugins.org/specification/>
- 本仓：`docs/superpowers/specs/2026-11-28-codex-compatibility-hardening-design.md`（Codex 同类设计，本文件的直接先例）
- 本仓：`AGENTS.md`「版本管理规则」「提交与推送」；`.githooks/README.md`；`.githooks/check_skill_portability.py`

