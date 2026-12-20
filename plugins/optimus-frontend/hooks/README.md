# WPF / Avalonia 代码审查门禁 Hook

## 规范依据

⚠️ **改动本目录任何脚本或配置前，先读这一节。**

本 hook 的开发与修改遵从 **`knowledge-base/claude-code-hooks/`**（对 Claude Code 官方 hooks reference 的全量规范化，43 条索引条目）。与本门禁直接相关的条款：

| 条款 | 约束了什么 |
|---|---|
| `rules/01-event-selection.md § 3` | `PreToolUse` 可拦截，拦截以 `exit 2` 的效果为准 |
| `rules/03-output-contract.md § 1` | **策略型 hook 必须 `exit 2`**；`exit 1` 及其他非零码被当成非阻断错误直接放行 |
| `rules/03-output-contract.md § 1 超时` | `PreToolUse` 超时**不阻断**，工具调用继续——卡住的 hook 不能当闸门 |
| `rules/04-decision-control.md § 4` | hook 不是安全边界，故本门禁定位为"诚实门禁"（见下文局限性） |
| `rules/06-security-and-cost.md § 3` | 耗时按进程数估算（本机 Git Bash 单次 fork+exec 约 78ms），本 hook 触发频率为每次 Bash 调用 |
| `rules/06-security-and-cost.md § 5` | 仓库级一致性门禁必须落 `.githooks/`（两 harness 通用）；Claude 规则只约束 Claude，Codex hook 边界见 `.claude/rules/hook-conventions.md` |

排查「hook 没报错但没效果」查 `rules/03 § 8 静默失效清单`。

改动 hook 配置或脚本后，提交前跑 `python .githooks/check_hook_configs.py .`（`pre-commit` 已含该检查），并按 `AGENTS.md` 触发矩阵升本插件两份 `plugin.json`。仓库内的完整约定见 `.claude/rules/hook-conventions.md`（编辑 `plugins/*/hooks/**` 时自动载入）。

## 功能说明

拦截 `git commit`（含 `--amend`），按文件类型要求先过对应的审查 skill，未审查则阻止提交并提示先调用该 skill：

| 类别 | 触发文件 | 审查 skill | 标记文件 |
|---|---|---|---|
| `wpf` | `.xaml` | `wpf-code-review` | `wpf.hash` |
| `avalonia` | `.axaml` | `avalonia-code-review` | `avalonia.hash` |

两类各自独立判定：审查并标记其中一类，不会放行另一类。

后缀匹配不区分大小写：`A.XAML`、`Main.Axaml` 与小写同样受门禁约束。

## 工作原理

- 门禁基于 **staged 文件内容的哈希**（按类别分别计算）判定是否"已审查"，不是基于文件名——只要内容变化，哈希变化，标记失效，必须重新走审查
- 标记文件存放在 `.git/optimus-review-marks/` 下的 `wpf.hash` 与 `avalonia.hash`（仓库本地，不会被提交，多仓库互不干扰）
- 若某类别在 staged 区没有改动，该类别不拦；两类都没有，或当前 Bash 命令不含 `git commit`，直接放行，不产生任何感知

## 使用方式

1. 正常修改 `.xaml` / `.axaml` 文件、`git add` 后尝试提交
2. 若命中门禁，Claude Code / Codex 会看到阻塞提示（同一次提交含两类文件时会一并列出），按提示调用对应的 `wpf-code-review` / `avalonia-code-review` 完成审查、修复问题
3. 审查通过后，**只标记已审查的那一类**（`mark` 必须带类别参数，缺省或非法参数会报错退出）：
   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/hooks/pretooluse/review-gate.sh" mark wpf
   bash "${CLAUDE_PLUGIN_ROOT}/hooks/pretooluse/review-gate.sh" mark avalonia
   ```
4. 重新提交即可放行

## 局限性

这是**诚实门禁**，不是**强制门禁**——它防止的是"无意中漏掉审查步骤"，依赖模型按提示真实调用审查 skill 后才执行 `mark`。它不能防止刻意跳过审查直接执行 `mark` 命令。若需要不可绕过的强制校验，需要走原生 Git `pre-commit` hook（本仓库当前未采用此方案）。

本门禁只在 Claude Code / Codex 会话内通过 Bash/shell 工具执行 `git commit` 时生效；用户在终端直接手动提交、或通过 IDE/CI 提交，不受此门禁约束。Codex 侧若未在 `/hooks` 中信任插件 hooks，门禁不会运行。

## 依赖

- Git（`git diff --cached`）
- `sha256sum`（Git for Windows 自带的 Git Bash 环境已包含）

判断当前命令是否为 `git commit` 用纯 bash 正则在 hook 输入上匹配，**不起解释器**——Git Bash 自带环境没有 `python3`，解析失败会让门禁静默放行；且这里每次 Bash 调用都要付一次进程开销。

## 双 harness 分发

- **Claude Code**：读取 `hooks/hooks.json`。
- **Codex 0.179.0+**：读取 `.codex-plugin/plugin.json` 的 `hooks` 字段指向的 `hooks/codex-hooks.json`，复用同一份 `hooks/pretooluse/review-gate.sh`。Codex 0.179.0 实测 PreToolUse 的 `tool_name` 为 `Bash`、命令文本在 `tool_input.command`，与上面的 bash 正则兼容；退出码 2 + stderr 会阻断工具调用并把 stderr 作为 feedback 回传给模型。
- **Codex 信任**：安装插件后 hooks 默认为 `untrusted`，需在 Codex 会话内执行 `/hooks` 审核并信任，门禁才会执行；非交互自动化仅在已自行审核时可用 `--dangerously-bypass-hook-trust`。
- **Windows**：Codex hook 子进程 PATH 中没有 `bash`，因此 `codex-hooks.json` 的 `commandWindows` 经 `hooks/run-bash-hook.ps1` 定位 Git for Windows 的 `bash.exe` 后调用同一脚本；Linux/macOS 使用 `command` 直接调用 `bash`。
