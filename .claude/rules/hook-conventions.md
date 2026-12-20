---
paths:
  - "plugins/*/hooks/**"
---

> **本仓库 Claude Code hook 的开发、修改、评审，一律以 `knowledge-base/claude-code-hooks/` 为规范依据；Codex 插件 hook 的实测边界见 `knowledge-base/tools/reference/codex-cli.md`。** Claude Code 侧已对官方 hooks reference 做全量规范化（43 条索引条目），不要凭记忆或类比推导 hook 行为——先按下表定位到对应规则文件，用 `index.jsonl` 的 `file` + `anchor` 读原文。本篇只承载**本仓库专属约定**。

## 规范依据映射（Claude Code）

| 你要做的事 | 查哪一份 |
|---|---|
| 选哪个事件、能不能拦截、cadence 多高 | `rules/01-event-selection.md` |
| 写在哪个文件、matcher 怎么求值、`if` / exec form / 路径占位符 | `rules/02-configuration.md` |
| exit code、stdout JSON、`systemMessage` 交付去向、超时 | `rules/03-output-contract.md` |
| 拦截 / 改写 / 放行的决策字段 | `rules/04-decision-control.md` |
| `async` / `asyncRewake` | `rules/05-async-execution.md` |
| workspace trust、编写实践、进程成本、PowerShell 占位符 | `rules/06-security-and-cost.md` |
| 34 个事件 × 6 个维度的能力对照 | `reference/event-capability-matrix.md` |

**排查「hook 没报错但没效果」直接查 `rules/03 § 8 静默失效清单`**——15 种形态按排查顺序列全，每行给出判据出处。

## 本仓专属约定

**改 `plugins/*/hooks/` 内任何脚本或配置，必须同步升该插件的两份 `plugin.json`**（`.claude-plugin/` 与 `.codex-plugin/` 同值），幅度判定见 `AGENTS.md` 的触发矩阵。`hooks/README.md` 也在此目录内，改它一样要升版。

**提交前必须跑机械自检**，它是 `.githooks/pre-commit` 的第 2 项检查，也可单独执行：

```bash
python .githooks/check_hook_configs.py .
python .githooks/run_unit_tests.py   # 自动发现并逐目录执行全部单测
```

⚠️ **该脚本只覆盖可机械判定的约束**（Claude 侧：未知事件名、不支持 matcher 的事件却配了 matcher、`async` 配在需要用户可见输出的事件上、handler 类型与事件不匹配、mcp 工具名缺 `.*` 等；Codex 侧：未知事件名、handler 结构、`${CLAUDE_PLUGIN_ROOT}` 引用路径存在且不越界、timeout 合法性），**不能替代人工核对**。它对定位不到引用脚本的 Claude 侧用法刻意不报——宁可漏报也不误报。

## 双 harness 分工

**Claude 的 `hooks/hooks.json` 不会被 Codex 读取。** Codex 0.179.0 通过 `.codex-plugin/plugin.json` 的 `hooks` 字段加载 Codex 自己的 hooks 配置；本仓约定文件名 `plugins/<plugin>/hooks/codex-hooks.json`（只放已验证的 Codex 事件，当前为 `PreToolUse` 提交门禁），并复用同一份 `hooks/pretooluse/*.sh` 脚本。

- 面向本仓库自身的一致性门禁**禁止**只写在 `plugins/*/hooks/` 里，必须落在 `.githooks/`（git 原生钩子，两个 harness 同等生效）。
- 插件对外发布的 hook 若承载功能承诺，`hooks/README.md` 必须写清它在 Claude Code / Codex 各自是否生效、Codex 需要 `/hooks` 信任。
- 新增或删除 `hooks/hooks.json` 中的事件时：已向 Codex 分发的（在 `codex-hooks.json` 中声明），不需要排除项；**未向 Codex 分发的**必须同步 `.githooks/codex_component_exclusions.json`（每个事件一条 `kind: hook`、`id` 为事件名），否则门禁第 9 项报「未声明」或「陈旧排除项」。
- Codex hooks 文件必须由 `.codex-plugin/plugin.json` 的 `hooks` 字段指向；未被声明的 `hooks/codex-hooks.json` 会被门禁判为死文件。

## Codex 0.179.0 实测约定

- **信任是闸门**：`codex plugin add` 后插件 hooks 处于 `untrusted`，需在 `/hooks` 中信任后才会执行；非交互自动化 `codex exec` 可用 `--dangerously-bypass-hook-trust`，但不能把它当作普通用户的分发前提。
- **事件与 I/O**：`PreToolUse` 的 stdin JSON 实测为 `tool_name: "Bash"`、`tool_input.command`（与 Claude 侧门禁脚本的正则兼容）；退出码 2 + stderr 会阻断工具调用，stderr 文本作为 feedback 回传给模型；`${CLAUDE_PLUGIN_ROOT}` 会展开为插件缓存根，同名环境变量也会设置。
- **Windows 无 bash 在 PATH**：Codex hook 子进程直接执行 `bash ...` 会以退出码 1 失败并放行。因此 `codex-hooks.json` 必须同时给 `commandWindows`，经 `hooks/run-bash-hook.ps1` 定位 Git for Windows 的 `bash.exe` 后调用同一脚本。三个插件的 `run-bash-hook.ps1` 必须字节一致，由 `test_bundled_helper_copies.py` 守护。
- **未知事件静默忽略**：Codex 0.179.0 的事件表没有 Claude 的 `Notification`（有 `PermissionRequest`）；写了未知事件不会报错，只会不生效，所以门禁脚本在 `.githooks/check_hook_configs.py` 中拦截。

## 本仓已登记的 hook 配置

| 位置 | 事件 | 用途 | Codex 分发 |
|---|---|---|---|
| `plugins/optimus-backend/hooks/hooks.json` | `PreToolUse`（matcher `Bash`） | staged `.cs` 未经 `csharp-code-review` 时拦 `git commit` | ✅ `hooks/codex-hooks.json`（同一脚本） |
| `plugins/optimus-frontend/hooks/hooks.json` | `PreToolUse`（matcher `Bash`） | staged `.xaml` 未经 `wpf-code-review`、或 staged `.axaml` 未经 `avalonia-code-review` 时拦 `git commit` | ✅ `hooks/codex-hooks.json`（同一脚本） |
| `plugins/optimus-devops/hooks/hooks.json` | `PreToolUse`（matcher `Bash`） | 未经 `commit-message-review` 审查的 `git commit` 命令被拦（按命令文本 hash 判定） | ✅ `hooks/codex-hooks.json`（同一脚本） |
| `plugins/optimus-devops/hooks/hooks.json` | `SessionStart` | 技巧轮播（**必须同步**，`async` 会让 `systemMessage` 只交付给 Claude） | ❌ 仅 Claude Code（技巧内容来自 Claude Code changelog） |
| `plugins/optimus-devops/hooks/hooks.json` | `Notification`（matcher `permission_prompt`） | Windows toast 通知（`async: true` 刻意保留，纯副作用且该事件本就丢弃 `systemMessage`） | ❌ 仅 Claude Code（Codex 无此事件） |

新增 hook 配置后，`check_hook_configs.py` 会自动扫到（Claude 侧 `plugins/*/hooks/hooks.json`、`.claude/settings*.json`；Codex 侧 `plugins/*/hooks/codex-hooks.json`），无需注册；但上表要手工补一行。
