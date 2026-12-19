# Kiro powers 试点实验结果（optimus-frontend）

> 日期：2026-12-19　·　对应 spec：`docs/superpowers/specs/2026-12-19-kiro-powers-adaptation-design.md` §10
> 环境：Windows 10 原生；`kiro-cli 3.13.0`；`codex-cli 0.179.0`；Git Bash `C:\Program Files\Git\usr\bin\bash.exe`
> 基线（试点改动之前，分支 `feat/kiro-powers-frontend`）：`codex_smoke.py` 通过「9 插件 / 54 skill / 3 MCP」；`run_repository_gates.py` 通过；`run_unit_tests.py` 78 个全部通过。
> 声明口径：未经 Kiro 实测前只可写「清单静态合规」，不得写「Kiro 下可用」。

## E1　根 `plugin.json` 与另两个 harness 共存

### 假设
H1：根 `plugin.json` 不干扰 Claude Code 与 Codex 对现有清单的读取。

### 观察

单一变量：`plugins/optimus-frontend/plugin.json`（spec §5.1 的试点版，`version` 4.0.0）有无。每组都用全新的 `CODEX_HOME`，跑 `python .githooks/codex_smoke.py .`。

| 组 | 根清单 | 次数 | 结果 |
|---|---|---|---|
| 基线 | 无 | 1 | 通过：9 插件 / 54 skill / 3 MCP |
| 实验 | 有 | 3 | **3 次全失败**：`mcp-enumeration` 缺 `avalonia-docs`、`mastergo-magic-mcp`、`microsoft-learn`；第 2、3 次 54 个 skill 全部可见 |
| 对照 | 无（移走后重跑） | 1 | 通过：9 插件 / 54 skill / 3 MCP |
| 诊断 | 有，且加 `"mcpServers": "./.codex-mcp.json"` | 1 | **仍失败**，同样缺 3 个 MCP |

- `codex mcp list --json`：带根清单时**一个 MCP 都枚举不到**；不带时是 3 个。
- 缓存目录里三份清单都在（`plugin.json`、`.claude-plugin/plugin.json`、`.codex-plugin/plugin.json`），安装本身成功，skill 仍可见——丢的只有 `.codex-plugin/plugin.json` 经 `mcpServers` 声明的 MCP。
- 实验组第 1 次另出现一次 `failed to activate plugin cache entry: 拒绝访问 (os error 5)`（落在 optimus-backend），重试未再出现，判为 Windows 文件锁的偶发噪声，与根清单无关。
- 诊断组说明：在根清单里补 `mcpServers` 字段**不能**让 Codex 恢复 MCP 枚举。
- 未跑：Claude `--plugin-dir` 回归、`plugin-validate`（需 PR）、官方 JSON Schema 离线对照——E1 的 Codex 项已命中失败信号，继续做其余项不改变结论。

### 结论

**E1 失败。** 假设 H1 在 Codex 侧不成立：只要 `plugins/optimus-frontend/` 根目录出现 `plugin.json`，Codex 就丢失该插件的全部 MCP（frontend 是唯一带 MCP 的插件，所以这正是 spec §4.2 方案 A 预测的最坏情形）。已在 spec 里预设的处置：试点 `plugin.json` 已移除，回到 spec §4.2 重选布局（方案 B：`dist/kiro/<name>/` 拷贝 + 漂移门禁，或放弃 power 形态、回到 skills 链接 + 手配 MCP）。**触发 GATE-A 停止条件，等待用户裁决。**

## E2　关键词激活、误激活与空闲上下文占用

### 假设
H2：中文关键词能稳定激活 frontend；power 方案的空闲上下文占用低于「skills 链接 + 手配 3 个 MCP」基线。

### 观察

### 结论

## E3　MCP 环境变量展开与 HTTP server 连通

### 假设
H3：Kiro 会把 `${MG_MCP_TOKEN}` 展开为真实值；两个 `streamable-http` server 能连上。

### 观察

### 结论

## E4　skill 正文中的 Claude 风格 MCP 工具名

### 假设
H4：agent 能把 `Avalonia Docs MCP` 之类的写法映射到命名空间化后的真实工具。

### 观察

### 结论

## E5　hooks 协议与 Windows 解析

### 假设
H5：1.1.0 power 的 `PreToolUse` `deny` 生效；Kiro 对 shell 工具发出 `shell` profile；裸 `bash` 解析到 Git Bash 而不是 WSL。

### 观察

### 结论

## E6　Kiro CLI 的安装、更新与免登录

### 假设
无单一假设，五个待回答问题：① 免登录 ② 复制或引用 ③ 更新语义 ④ `/powers` 列举 ⑤ 是否支持 URL。

### 观察

### 结论

## 决策

**用户裁决（2026-12-19）：放弃 power 形态，不做 Kiro powers 适配。** 依据 E1：方案 A（根 `plugin.json`）会让 Codex 丢失 frontend 的全部 MCP；方案 B（`dist/kiro/` 拷贝）需复制 skill 正文并新增漂移门禁，违反单一真源，而 power 形态的增量价值（MCP 按需加载、关键词门控）未经实测。E2–E6 未执行，spec 的 Phase 1a/1b 与 plan 的 Task 3–14 作废。

Kiro 用户继续走既有路径：`sync-skill-symlinks` 把 skill 链到 `~/.kiro/skills/` 或 `~/.agents/skills/`，MCP 在 Kiro 的 `mcp.json` 里手配（见 spec §4.1）。

| 项 | 结果 |
|---|---|
| E1 通过 | **否**（Codex 丢 3 个 MCP，3/3 复现，补 `mcpServers` 字段无效） |
| E3 / E5 / E6 / E2 / E4 | 未执行（前提消失） |
| 合并 1a + 1b | 不适用 |
| MasterGo 进 `mcp.json` | 不适用 |

若将来重启：先重新评估方案 B，并先用仓库外的临时副本跑 E2/E3/E5/E6 取得 Kiro 侧数据，再决定是否值得付出复制与漂移门禁的成本。
