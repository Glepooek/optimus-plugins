# Kiro Powers 适配（optimus-frontend）Implementation Plan

> **状态：已作废（2026-12-19）。** Task 1–2 已执行，E1 失败（根 `plugin.json` 使 Codex 丢失 frontend 全部 MCP），用户裁决放弃 power 形态；Task 3–15 不再执行。结论见 `docs/superpowers/reports/2026-12-19-kiro-powers-pilot-results.md`。本文件保留为决策记录。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `optimus-frontend` 能作为 Kiro power 经 Kiro CLI 安装（skills + MCP，随后 hooks），同时不改动 SKILL.md、不影响 Claude Code 与 Codex 两侧现有行为。

**Architecture:** 在 `plugins/optimus-frontend/` 根新增手写的 `plugin.json` / `mcp.json`（Agent Plugins 规范，第三份清单），skill 正文零复制。先用本机 Kiro CLI 跑 Phase 0 实验，由结果决定 1a 的内容；清单契约由 `.githooks/check_plugin_versions.py` 内新增的第 11 项门禁守住，hooks 在 1b 经 `review-gate.sh --protocol agent-plugins` 与第 12 项门禁加入。

**Tech Stack:** Python 3 标准库 `unittest`（无 pytest、无 jsonschema）、Bash（Git Bash）、Kiro CLI 3.13.0（本机已装）、Codex CLI 0.179.0（本机已装）。

**Spec:** `docs/superpowers/specs/2026-12-19-kiro-powers-adaptation-design.md`（下称「spec」，章节号 §n 均指它）。

## Global Constraints

- 只做 `optimus-frontend`；其余 8 个插件目录内**不得有任何文件改动**，marketplace 顶层 `version` 不变（spec §11.1）。
- 只做 Kiro CLI（V3）；Windows 原生；全员 CLI ≥ 3.9.0（spec §13.2）。IDE 路径只写进 README，不验收。
- 不改任何 `SKILL.md`（E4 失败时才例外，且升 Patch、不触发 darwin-skill 门禁）。
- 根 `plugin.json` 字段集仅限 `$schema, name, version, description, author, keywords, homepage, repository, license`（§3 第 3 条）；无 hooks 用 schema `1.0.0`，有 `hooks.json` 才用 `1.1.0` 且 `plugin.json`/`mcp.json`/`hooks.json` 三者同版本（§3 第 4 条）。
- `keywords`：6–20 个、不重复（大小写不敏感）、不含阻断词 `review, code, test, git, doc, file, 审查, 代码, 测试, 文档`（§5.2 K3/K5）。
- `mcp.json` 的 `type` ∈ `stdio | streamable-http | sse`；绝不出现 `"type": "http"`；远端 `url` 必须 HTTPS（§6、§9.1）。
- 三份清单（`.claude-plugin/`、`.codex-plugin/`、根）`version` 同值同改；1a 与 1b 各为 Minor（4.0.0 → 4.1.0 → 4.2.0；若合并则一次 4.1.0）（§11.1）。
- 实验不得使用真实 token，哨兵值为 `SENTINEL-123`；throwaway power 放在仓库外的临时目录，**不入仓**（§10 E3）。
- 提交只走 `commit-cc-plugin` skill；`master` 受保护，走特性分支 → PR → CI 全绿 → squash merge；禁止 `--no-verify`。分支名 `<type>/<简述>`，type 与 commit 的 Conventional Commits type 一致。
- 长文档/长代码分段写入（用户全局规则）；新增 `.py` 测试放 `.githooks/` 下即自动进入 `run_unit_tests.py`。
- 未经 Kiro 实测前，文档只可声称「清单静态合规」，不得声称「Kiro 下可用」（§10）。

## Review Focus

按「最可能咬到使用者」排序，每条在所属任务里有对应测试：

1. **keywords 大小写/空白重复**（`"WPF"` 与 `"wpf"`、带首尾空格）——Kiro 视为同词还是两词不明，门禁须按 `strip().lower()` 判重。→ Task 5
2. **有 `mcp.json`/`hooks.json` 却没有根 `plugin.json`**（孤儿组件）——Kiro 不会加载它们，却没人报错。→ Task 7
3. **`mcp.json` 写成 `"type": "http"` 或 stdio 的 `command` 带空格**（从 Claude 的 `.mcp.json` 直接抄会踩）。→ Task 6
4. **deny 理由含引号、反斜杠、换行、中文路径时输出的 JSON 不合法**——Kiro 把非法输出当「无意见」，门禁静默失效。→ Task 12
5. **hook 收到无 `tool_profile`、非 `shell` profile，或只有私有字段 `tool_name`/`tool_input` 的输入**：必须无输出放行（fail-open），不能凭私有字段判断。→ Task 12

## File Structure

| 文件 | 职责 | 阶段 |
|---|---|---|
| `docs/superpowers/reports/2026-12-19-kiro-powers-pilot-results.md`（新） | E1–E6 实测结论与 1a/1b 决策记录 | 0 |
| `plugins/optimus-frontend/plugin.json`（新） | Kiro 根清单 | 0 试点、1a 定稿 |
| `plugins/optimus-frontend/mcp.json`（新） | Kiro MCP 声明 | 0 试点、1a 定稿 |
| `.githooks/check_plugin_versions.py`（改） | 第 1 项扩展为三份同值；新增第 11 项 Kiro 清单契约 | 1a |
| `.githooks/test_check_plugin_versions.py`（改） | 上述两项的单测 | 1a |
| `.githooks/kiro_component_exclusions.json`（新） | Kiro 视图不分发的 Claude 组件登记 | 1a |
| `plugins/optimus-frontend/hooks/pretooluse/review-gate.sh`（改） | 增 `--protocol agent-plugins` | 1b |
| `.githooks/test_review_gate_agent_plugins.py`（新） | 上述脚本的协议单测（hook 目录不在测试发现范围内，故放这里） | 1b |
| `plugins/optimus-frontend/hooks.json`（新，插件根） | Kiro 1.1.0 hooks 声明 | 1b |
| `.githooks/check_hook_configs.py`（改）+ 测试 | 第 12 项 Kiro hooks 契约 | 1b |
| `AGENTS.md`、`README.md`、`.githooks/README.md`、`.githooks/repository_gates.py`、`.claude/rules/*`、`knowledge-base/tools/` | 文档与计数同步 | 1a / 1b |

## 阶段与决策门

```
Task 1 ─ Task 2(E1) ─┬─ Task 3(E6) ─┐
                     ├─ Task 4(E3) ─┼─ Task 5 → GATE-A（定 1a 内容）
                     └─ Task 4b(E5)─┘
Phase 1a: Task 6～11 （一个 PR）      Phase 1b: Task 12～14（E5 通过；先于 1a 通过则并入 1a 同一 PR）
```

- **GATE-A**：E1 失败 → 停，回 spec §4.2 改方案 B；E3 失败 → MasterGo 进排除表；E6 的 ①（免登录）失败 → 只做静态门禁。
- **GATE-B**：E5 失败（deny 不生效、无 `shell` profile，或裸 `bash` 落在 WSL 且无法靠 PATH 解决）→ 不做 Task 12–14，hook 保留在排除表。

---

## Phase 0：实验（本机已有 Kiro CLI 3.13.0 与 Codex CLI 0.179.0，E1–E6 均可本机执行）

### Task 1: 建分支、记基线、建结果报告骨架

**Files:**
- Create: `docs/superpowers/reports/2026-12-19-kiro-powers-pilot-results.md`

**Interfaces:**
- Produces: 报告文件，含 `## E1`…`## E6` 六节与 `## 决策` 一节；后续任务只往对应节追加「原始数据 + 结论（通过/失败）」。

- [ ] **Step 1: 建特性分支**：`git switch -c feat/kiro-powers-frontend`（type 与最终 commit 的 `feat` 对齐）。spec 与本 plan 文件随分支一起提交（Task 15）。
- [ ] **Step 2: 记 Codex 基线**：`$env:CODEX_HOME = "$env:TEMP\codex-base"; python .githooks/codex_smoke.py . > $env:TEMP\codex-base.txt`（PowerShell）。Expected：退出码 0，输出含 54 个 `plugin:skill` 与 `avalonia-docs`、`microsoft-learn`。
- [ ] **Step 3: 记门禁基线**：`python .githooks/run_repository_gates.py` 与 `python .githooks/run_unit_tests.py`，Expected：均退出码 0。
- [ ] **Step 4: 建报告骨架**：六个实验节各含「假设 / 观察 / 结论」三个空小节，并在文首记 `kiro-cli --version`（当前 3.13.0）、`codex --version`（0.179.0）、日期。

### Task 2: E1 — 根 `plugin.json` 与另两个 harness 共存

**Files:**
- Create: `plugins/optimus-frontend/plugin.json`（试点版，字段按 spec §5.1，`version` 暂与现有两份一致为 `4.0.0`）

**Interfaces:**
- Produces: 根清单文件，Task 3、4、5 在其上继续使用。

- [ ] **Step 1: 创建试点根清单**：内容照 spec §5.1 的 JSON，`$schema` 用 `1.0.0`，`version` 取 `4.0.0`（试点不升版）。`description` 仍保留「Hook 在 1b 之前仅 Claude Code 可用」一句。
- [ ] **Step 2: Codex 回归**：用新的 `CODEX_HOME` 重跑 `codex_smoke.py .`，把输出与 Task 1 基线逐行 diff（`fc` 或 `git diff --no-index`）。Expected：skill 列表与 MCP 枚举**无差异**。
- [ ] **Step 3: Claude 回归**：`claude --plugin-dir plugins/optimus-frontend` 之类的加载方式见 `test-locally` skill；确认 8 个 skill 与 3 个 MCP 仍出现。
- [ ] **Step 4: 离线 schema 对照**：取 agent-plugins.org 公布的 1.0.0 `plugin.schema.json`，用一次性脚本（无 `jsonschema`，手工逐字段对照或临时 `pip install` 到临时 venv，**不进仓库依赖**）核对试点清单；差异记入报告。
- [ ] **Step 5: 门禁回归**：`python .githooks/run_repository_gates.py`，Expected：仍通过（第 1 项当前只读两份清单，不会因根文件失败）。
- [ ] **Step 6: 记录结论**：在报告 `## E1` 写通过/失败。**失败 → 触发 GATE-A 的停止条件**，删除 `plugin.json` 并回 spec §4.2。`plugin-validate` 只能在 PR 上验证，记为「待 Task 15 的 PR 确认」，在该 PR 里作为附加验收项。

### Task 3: E6 — Kiro CLI 安装、更新与免登录

**Files:** 无仓库文件改动；只写报告 `## E6`。

**Interfaces:**
- Consumes: Task 2 的根 `plugin.json`。
- Produces: 五个问题的明确答案，决定 Task 9 的 README 安装/更新步骤。

- [ ] **Step 1: 免登录**：在**未登录**状态（或先 `kiro-cli logout`，记录原状态以便恢复）执行 `kiro-cli powers install plugins/optimus-frontend`。记录是否要求登录、完整输出、退出码。
- [ ] **Step 2: 复制还是引用**：安装后在源目录临时加一个无害文件，查看 Kiro 的 power 存放目录（先用 `kiro-cli powers install -v` 的详细日志定位）里是否出现，据此判定复制/引用。
- [ ] **Step 3: 更新语义**：改源目录里 `plugin.json` 的 `description` 一个字，重跑 `install`；再试 `uninstall` 后 `install`。记录哪种能让改动生效、是否报「已存在」。本机 CLI `powers` 只有 `install`/`uninstall`，**没有 update 子命令**，这一点直接写进 README。
- [ ] **Step 4: 列举**：在 kiro-cli 会话里用 `/powers` 看能否列出已装 power，记录输出。
- [ ] **Step 5: URL**：执行 `kiro-cli powers install https://github.com/Glepooek/optimus-plugins`，记录是否支持（预期不支持，F7）。
- [ ] **Step 6: 复原并记录**：`kiro-cli powers uninstall optimus-frontend`，复原登录状态；在报告 `## E6` 写五个答案。**① 失败（要求登录）→ 全文改为「CI 永久只做静态门禁」**，不影响 1a 内容。

### Task 4: E3 — MCP 环境变量展开与 HTTP server 连通

**Files:**
- Create（仓库外）: `%TEMP%\kiro-e3\echo-env-power\{plugin.json, mcp.json, echo_env.py}`，**不入仓**
- Create: `plugins/optimus-frontend/mcp.json`（试点版，内容照 spec §6，含 MasterGo）

**Interfaces:**
- Produces: `mcp.json` 试点版；报告 `## E3` 给出「MasterGo 是否进 mcp.json」的二选一结论，Task 6、8 据此取舍。

- [ ] **Step 1: 写 throwaway power**：`echo_env.py` 是一个约十行的 stdio MCP server，暴露工具 `echo_env`，返回环境变量 `MG_MCP_TOKEN` 的值；其 `mcp.json` 写 `"env": {"MG_MCP_TOKEN": "${MG_MCP_TOKEN}"}`，`command` 用 `python`。清单字段同 §5.1 最小集。
- [ ] **Step 2: 带哨兵启动**：PowerShell 里 `$env:MG_MCP_TOKEN = "SENTINEL-123"` 后**再**启动 `kiro-cli`（CLI 不自动读 `.env`），`powers install` 该临时 power，调用 `echo_env`。Expected：返回 `SENTINEL-123`。若返回 `${MG_MCP_TOKEN}` 字面量或空 → E3 失败。
- [ ] **Step 3: 对照变量**：再装一份把 `env` 值写成字面量 `"LITERAL-1"` 的变体，确认回显 `LITERAL-1`（证明工具本身没问题，单一变量成立）。
- [ ] **Step 4: 真实 frontend 试点**：放入 `plugins/optimus-frontend/mcp.json`（spec §6 原文），重装 frontend，`/mcp` 查看 `avalonia-docs`、`microsoft-learn` 是否连接且工具数 > 0，server 名是否为 `power-optimus-frontend-…`。MasterGo 因无真实 token 不要求连通，只观察 `npx` 在 Windows 原生能否启动该进程（有无 `.cmd` 相关报错）。
- [ ] **Step 5: 记录并决策**：报告 `## E3` 写回显值、`/mcp` 输出、「未批准环境变量」提示情况。**失败 → MasterGo 不写进 `mcp.json`**，在 Task 8 的排除表登记。

### Task 4b: E5 — hooks 协议与 Windows 解析（决定 1b 能否并入 1a）

**Files:**
- Create（仓库外）: `%TEMP%\kiro-e5\probe-power\{plugin.json, hooks.json, probe.sh}`，**不入仓**

**Interfaces:**
- Produces: 报告 `## E5` 的五项观察；GATE-B 的通过/不通过结论。

- [ ] **Step 1: 写 1.1.0 throwaway power**：`plugin.json` 的 `$schema` 为 1.1.0；`hooks.json` 只挂 `PreToolUse`，handler 为 `{"command":"bash","args":["${PLUGIN_ROOT}/probe.sh"]}`。`probe.sh` 把 stdin 原样、`uname -a`、`command -v git`、`date +%s%N` 追加写到 `%TEMP%\kiro-e5\log.txt`；当 stdin 含 `kiro-probe` 时输出 `{"decision":"deny","reason":"PROBE-DENY"}` 并 `exit 0`，否则**无任何输出**。
- [ ] **Step 2: 安装并触发**：`kiro-cli powers install` 该目录，在会话里让 agent 执行一条含 `kiro-probe` 的 shell 命令，再执行一条普通命令。
- [ ] **Step 3: 观察五项**：① deny 理由 `PROBE-DENY` 是否呈现给 agent、命令是否真被拦；② 日志里 stdin 是否含 `tool_profile.name == "shell"`；③ `uname -a` 与 `command -v git` 显示落在 Git Bash（`MINGW64`）还是 WSL（`Linux`）；同时 `where bash` 的顺序（本机 `C:\Program Files\Git\usr\bin\bash.exe` 已存在，需另查 `System32\bash.exe` 是否也在 PATH 且排序在前）；④ 单次调用延迟（相邻时间戳差）；⑤ 记 `kiro-cli --version`。
- [ ] **Step 4: 记录并走 GATE-B**：全部满足 → E5 通过，1b 可并入 1a；任一失败 → 在报告写明失败项，1b 搁置，Task 12–14 不做。

### Task 5: 汇总决策（GATE-A）并评估 E2/E4

**Files:**
- Modify: `docs/superpowers/reports/2026-12-19-kiro-powers-pilot-results.md`（`## 决策` 节）

**Interfaces:**
- Produces: 决策表，字段固定为 `{E1, E3, E5, E6①, 合并1a+1b?, MasterGo进mcp.json?}`，Task 6 起每个任务都引用它。

- [ ] **Step 1: 填决策表**：把 Task 2/3/4/4b 的通过/失败汇总为上述六个布尔项。
- [ ] **Step 2: 跑 E4（只读，需 E3 通过）**：在 Kiro 里让 agent 用 `avalonia-wpf-migration` 做一次只读的 Avalonia 文档查询 3 次，记录每次是否无需提示就调用到 `power-optimus-frontend-avalonia-docs-*`。≥ 2/3 通过即 E4 通过；失败则在决策表加一项「需另立任务改 skill 措辞」，**不在本 plan 内做**（spec §10 E4）。
- [ ] **Step 3: 跑 E2（关键词）**：按 spec §10 E2 的 8 正例 + 6 反例各提问一次，用 `/context show` 记录激活与否；样本问句写进报告附录。阈值：正例命中 ≥ 75%、反例误激活 ≤ 1/6。**未达阈值 → 按 spec E2「失败后果」只调整 `keywords` 重测最多两轮，不推翻方案**；最终 `keywords` 写回试点 `plugin.json`。
- [ ] **Step 4: 提交决策点**：把报告路径与决策表贴给用户确认（E1 失败或 E6① 失败会改变 1a 范围，必须让用户知道），再进入 Phase 1a。

---

## Phase 1a：skills + MCP（一个 PR；门禁先行，清单定稿在后）

> 门禁实现都在 `.githooks/check_plugin_versions.py`，测试在 `.githooks/test_check_plugin_versions.py`（沿用 `make_plugin` / `make_codex_plugin` 这类夹具写法，新增 `make_kiro_plugin(root, name, manifest=None, mcp=None, hooks=None, version="1.0.0")`：在 `make_codex_plugin` 之上写根 `plugin.json` / `mcp.json` / `hooks.json`，`manifest` 缺省为一份合法的最小清单，`keywords` 取 6 个无阻断词的值）。测试运行：`python -m unittest .githooks/test_check_plugin_versions.py` 不能跨目录发现，须 `cd .githooks && python -m unittest test_check_plugin_versions -v`。

### Task 6: 第 1 项扩展——含根 `plugin.json` 的插件，三份版本同值

**Files:**
- Modify: `.githooks/check_plugin_versions.py`（`check_plugin`，约 42–92 行）
- Test: `.githooks/test_check_plugin_versions.py`（`TestCheckPluginVersions` 末尾追加）

**Interfaces:**
- Produces: `check_plugin(plugin_dir)` 行为扩展：若 `plugin_dir/"plugin.json"` 存在，则读取并与另两份比对 `version`；无根清单时行为与现状逐字相同。

- [ ] **Step 1: 写失败测试**：`test_root_manifest_same_version_passes`；`test_root_manifest_version_mismatch_names_all_three`（断言报错同时含三个值与「`plugin.json`」字样，且不指明哪一份是真源，沿用现有 `test_error_message_does_not_name_an_authoritative_side` 的口径）；`test_root_manifest_invalid_json_reported_not_raised`；`test_root_manifest_missing_version_reported`；`test_plugin_without_root_manifest_still_two_way`（另两份不同值仍恰好 1 条问题）。
- [ ] **Step 2: 跑测试确认失败**：`cd .githooks && python -m unittest test_check_plugin_versions.TestCheckPluginVersions -v`，Expected：新增 5 条中至少 3 条 FAIL。
- [ ] **Step 3: 实现**：在 `check_plugin` 的版本比对处，把 `{claude, codex}` 扩成「存在则加入根清单」的有序三元组再比对，不一致时报错文案列出每一份的路径与值，保留「请按改动性质确定版本号并把全部写成该值」的现有提示。不新增函数。
- [ ] **Step 4: 跑测试确认通过**：同 Step 2 命令，Expected：全 PASS，且原有用例无回归。

### Task 7: 第 11 项（上）——根 `plugin.json` 契约与 keywords 规则、孤儿组件

**Files:**
- Modify: `.githooks/check_plugin_versions.py`（新增常量与函数，放在 `check_codex_contract` 之后、`main` 之前）
- Test: `.githooks/test_check_plugin_versions.py`（新增 `class TestKiroRootManifest`）

**Interfaces:**
- Produces（常量，值照 spec §3、§5.2，集中放一处并在注释里写「依据 spec §3/§5.2，改动前复核 Kiro 文档页 Last updated」）：
  - `KIRO_ROOT_KEYS = {"$schema","name","version","description","author","keywords","homepage","repository","license"}`
  - `KIRO_SCHEMAS = {"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json","https://agent-plugins.org/schemas/1.1.0/plugin.schema.json"}`
  - `KIRO_BLOCKED_KEYWORDS = frozenset({"review","code","test","git","doc","file","审查","代码","测试","文档"})`
  - `KIRO_KEYWORD_RANGE = (6, 20)`
- Produces（函数）：`check_kiro_root(plugin_dir) -> list[str]`，只检查**含根 `plugin.json` 或含孤儿 `mcp.json`/`hooks.json`** 的插件；其余插件返回 `[]`。

- [ ] **Step 1: 写失败测试**（每条用 `make_kiro_plugin` 造插件，断言返回的问题列表）：
  - `test_valid_root_manifest_passes` → `[]`
  - `test_unknown_top_level_key_rejected`（加 `"displayName"`）→ 1 条，含键名
  - `test_schema_outside_allowed_set_rejected`（`.../0.9.0/...`）
  - `test_missing_required_fields`：对 `description`、`author`（或 `author.name`）、`keywords` 各 `subTest`，缺一报一条
  - `test_name_must_equal_dir_and_other_manifests`
  - `test_keywords_duplicate_is_case_and_whitespace_insensitive`：`["WPF","wpf",…]` 与 `[" xaml","xaml",…]` 各报重复
  - `test_keywords_count_boundaries`：5 个与 21 个失败，6 个与 20 个通过
  - `test_keywords_blocked_terms`：`["review",…]`、`["审查",…]`、`[" Test ",…]`（判定前 `strip().lower()`）均失败
  - `test_keywords_non_string_item_rejected`
  - `test_orphan_mcp_json_without_root_manifest`、`test_orphan_hooks_json_without_root_manifest`：插件根有 `mcp.json`/`hooks.json` 而无 `plugin.json` → 各 1 条，含「孤儿」二字
  - `test_plugin_without_any_kiro_file_returns_empty`（其余 8 个插件的现状）
- [ ] **Step 2: 跑测试确认失败**：`cd .githooks && python -m unittest test_check_plugin_versions.TestKiroRootManifest -v`，Expected：`AttributeError`/FAIL。
- [ ] **Step 3: 实现** `check_kiro_root`，复用现有 `_load`；所有报错以 `[<plugin 名>] ` 开头，与现有文案风格一致。
- [ ] **Step 4: 跑测试确认通过**。

### Task 8: 第 11 项（中）——`mcp.json` 契约

**Files:**
- Modify: `.githooks/check_plugin_versions.py`
- Test: `.githooks/test_check_plugin_versions.py`（新增 `class TestKiroMcp`）

**Interfaces:**
- Consumes: Task 7 的常量与 `make_kiro_plugin`。
- Produces: `check_kiro_mcp(plugin_dir, root_manifest) -> list[str]`；`KIRO_MCP_TYPES = frozenset({"stdio","streamable-http","sse"})`。`check_kiro_root` 在根清单读取成功且存在 `mcp.json` 时调用它并合并结果。

- [ ] **Step 1: 写失败测试**：
  - `test_valid_mcp_passes`（一个 `streamable-http` + 一个 `stdio`）
  - `test_type_http_rejected`（直接抄 Claude 写法 `"type":"http"`；断言报错文案里点出合法取值）
  - `test_missing_type_rejected`
  - `test_stdio_command_must_be_single_token`（`"npx -y foo"` 失败，`"npx"` 通过）
  - `test_remote_url_must_be_https`（`http://example.com` 失败；`http://localhost:8080`、`http://127.0.0.1:1` 通过）
  - `test_env_must_not_define_plugin_placeholders`（`env` 含 `PLUGIN_ROOT` 键失败）
  - `test_schema_version_must_match_plugin_json`（mcp.json 1.0.0 而 plugin.json 1.1.0 失败）
  - `test_missing_mcpservers_object_reported_not_raised`、`test_invalid_json_reported_not_raised`
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现** `check_kiro_mcp`，并接入 `check_kiro_root`。
- [ ] **Step 4: 跑测试确认通过**。

### Task 9: 第 11 项（下）——从真实组件反推、Kiro 排除表、接入 `main`

**Files:**
- Modify: `.githooks/check_plugin_versions.py`（`load_exclusions` 加可选参数 `rel=EXCLUSIONS_REL`；新增 `KIRO_EXCLUSIONS_REL = ".githooks/kiro_component_exclusions.json"`、`kiro_declared`、`check_kiro_contract`；`main` 增加一段输出）
- Test: `.githooks/test_check_plugin_versions.py`（新增 `class TestKiroContract`，并复用现有 `write_exclusions` 增加 `rel` 参数或另写 `write_kiro_exclusions`）

**Interfaces:**
- Consumes: `component_inventory(plugin_dir)`（Claude 侧真实组件，不改）、Task 7/8 的函数。
- Produces: `kiro_declared(plugin_dir) -> set[tuple[str, str]]`（`("mcp-server", server_id)` 来自根 `mcp.json`，`("hook", event)` 来自根 `hooks.json`）；`check_kiro_contract(repo_root) -> list[str]`；`main()` 在 Codex 契约之后打印「Kiro 清单契约校验通过/未通过」并影响退出码。

- [ ] **Step 1: 写失败测试**（只对含根 `plugin.json` 的插件生效）：
  - `test_all_claude_components_declared_passes`
  - `test_mcp_server_missing_in_kiro_view_requires_exclusion`
  - `test_hook_event_missing_in_kiro_view_requires_exclusion`
  - `test_excluded_component_passes`
  - `test_stale_exclusion_reported`（组件已不存在，或 `path` 写错）
  - `test_exclusion_conflicts_with_declaration`（既排除又声明）
  - `test_exclusion_for_plugin_without_root_manifest_is_stale`
  - `test_plugins_without_root_manifest_are_not_checked`（有 Claude 组件、无根清单、无排除项 → `[]`）
  - `test_missing_kiro_exclusion_file_treated_as_empty`
  - `test_main_prints_kiro_section_and_fails_on_problem`（`subprocess` 调 `main` 或直接调并捕获 stdout）
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现**：判据与现有 `check_codex_contract` 第 453–464 行完全同构（未声明且未排除 / 陈旧排除（按 `(kind,id,path)` 三元组比对）/ 排除与声明冲突），区别只有「声明集合」来自 `kiro_declared`、排除表来自 Kiro 那份。不要抽象成通用函数——两处判据将来可能分叉（spec §8.3：另起文件而非加 `harness` 字段）。
- [ ] **Step 4: 跑测试确认通过**，再跑整个 `test_check_plugin_versions`，Expected：无回归。
- [ ] **Step 5: 对真实仓库跑一次**：`python .githooks/check_plugin_versions.py .`。此时 Task 2/4 的试点 `plugin.json`、`mcp.json` 在仓库里，Expected：Kiro 契约会**失败**（frontend 的 hook 组件未声明也未排除）——这是预期，由 Task 10 收口。

### Task 10: 清单定稿、排除表与版本升级（1a 收口）

**Files:**
- Modify: `plugins/optimus-frontend/plugin.json`、`plugins/optimus-frontend/mcp.json`（按决策表定稿）
- Create: `.githooks/kiro_component_exclusions.json`
- Modify: `plugins/optimus-frontend/.claude-plugin/plugin.json`、`plugins/optimus-frontend/.codex-plugin/plugin.json`、`plugins/optimus-frontend/plugin.json`（三份 `version` 同升 Minor：`4.0.0` → `4.1.0`；合并 1b 时同样一次到 `4.1.0`）

**Interfaces:**
- Consumes: Task 5 决策表中的 `MasterGo进mcp.json?`、`合并1a+1b?`。
- Produces: 通过第 1 项与第 11 项的真实仓库状态。

- [ ] **Step 1: 定稿 `mcp.json`**：`MasterGo进mcp.json? = 是` 则保持三个 server；`否` 则删去 `mastergo-magic-mcp`，并在排除表登记 `{plugin:"optimus-frontend", kind:"mcp-server", id:"mastergo-magic-mcp", path:".mcp.json", reason:"Kiro 不展开 ${MG_MCP_TOKEN}，见 pilot-results E3"}`。无论哪种，文件里不得有 `"type":"http"`。
- [ ] **Step 2: 登记 hook 排除项**（仅 1b 不并入时）：`{plugin:"optimus-frontend", kind:"hook", id:"PreToolUse", path:"hooks/hooks.json", reason:"1a 期间 Kiro hooks 尚未分发，spec §7.1；1b 落地时删除本条"}`。文件结构 `{"exclusions":[…]}`，字段集同 Codex 表（`plugin/kind/id/path/reason`）。
- [ ] **Step 3: 定稿根 `plugin.json`**：`keywords` 取 Task 5 Step 3 调整后的最终值；`description` 如实反映分发的组件（hook 未分发时保留「提交前审查门禁 Hook 仅 Claude Code 可用」一句；MasterGo 未分发时不得写「内置 MasterGo MCP」）。
- [ ] **Step 4: 三份同升版本**：三份 `version` 都改为 `4.1.0`。
- [ ] **Step 5: 跑门禁与单测**：`python .githooks/run_repository_gates.py` 与 `python .githooks/run_unit_tests.py`，Expected：均退出码 0，输出含「Kiro 清单契约校验通过」。
- [ ] **Step 6: 回归 Codex**：新 `CODEX_HOME` 重跑 `codex_smoke.py .` 并与 Task 1 基线 diff，Expected：skill 与 MCP 枚举无差异。
- [ ] **Step 7: 复装到 Kiro**：`kiro-cli powers uninstall optimus-frontend` 后 `install plugins/optimus-frontend`，确认能装上、`/powers` 可见；这一步是「静态合规之外」的唯一实机证据，结果写入报告。

### Task 11: 文档与计数同步（1a）

**Files:**
- Modify: `AGENTS.md`、`README.md`、`.githooks/README.md`、`.githooks/repository_gates.py`（docstring 与 Gate 注释）、`.claude/rules/skill-conventions.md`（「跨 harness 可移植性」节）
- Create: `knowledge-base/tools/` 下 Agent Plugins 规范与 Kiro CLI 两条记录（经 `record-tools` skill，**不手写**）

**Interfaces:**
- Consumes: Task 3 报告的五个答案（决定 README 安装/更新步骤的措辞）。
- Produces: 全仓无「十项 / 10 个逻辑检查」残影。

- [ ] **Step 1: 改计数**：当前真实出现处（已 grep 确认）：`AGENTS.md` 第 179、187、194、225 行附近，`.githooks/README.md` 第 32、34、38 行附近，`.githooks/repository_gates.py` 第 10–11 行。「10 个逻辑检查」→「11 个」，脚本数仍为 7（不新增脚本）；`.githooks/README.md` 的检查项表新增第 11 行「Kiro 清单契约」，「不拦会怎样」写：Kiro 对非法清单可能整包拒载、关键词写歪则激活不稳，且都不报错。第 1 项那一行改为「含根 `plugin.json` 时三份同值」。
- [ ] **Step 2: AGENTS.md 三 harness 化**：「必要差异」表加 Kiro 列（安装入口 `git clone` + `kiro-cli powers install <本地路径>`；提交流程同 Codex；Hooks 1a 不分发；组件：根 `plugin.json`/`mcp.json`，排除表 `.githooks/kiro_component_exclusions.json`）；写明「Kiro 视图当前仅 `optimus-frontend`」。
- [ ] **Step 3: README**：新增 Kiro 安装段，按 E6 结论写 CLI 路径与更新步骤（`powers` 只有 `install`/`uninstall`，更新需 `uninstall` 再 `install`——以 Task 3 实测为准，不一致以实测为准）；`MG_MCP_TOKEN` 须在启动 CLI **前**设置（PowerShell 示例：`$env:MG_MCP_TOKEN = "<token>"`）；F9 重复装载提示（与 `sync-skill-symlinks` 二选一）；IDE URL 须带 `/tree/master/`（只写不验收）；声明最低 CLI 3.9.0；能力矩阵加 Kiro 列。
- [ ] **Step 4: skill-conventions**：在「跨 harness 可移植性」节补一行说明 Kiro 视图不要求 SKILL.md 改动，并指向 spec §3；E4 失败才加 MCP 工具名条款（本 plan 不做）。
- [ ] **Step 5: record-tools**：调用 `record-tools` skill 分别登记 Agent Plugins 规范与 Kiro CLI，写入已验证行为（无 marketplace 清单；CLI 只认本地路径；hook 失败 = 无意见；无效 `hooks.json` 整包失效；`powers` 子命令仅 install/uninstall）。此前先按 AGENTS.md 要求检索 `knowledge-base/tools/` 确认无同名条目。
- [ ] **Step 6: 校验**：`python .githooks/run_repository_gates.py`、`python .githooks/run_unit_tests.py`，以及三项数据检查：`python .claude/skills/knowledge-base-maintain/scripts/check_index.py`、`check_refs.py`、`python .claude/skills/sync-cc-tips/scripts/validate_tips.py`。Expected：全部通过；再 `grep -rnE "十项|10 个逻辑|十个逻辑" AGENTS.md .githooks` 无残留。

---

## Phase 1b：hooks（仅当 GATE-B 通过；E5 先于 1a 通过时与 1a 并入同一 PR）

> `review-gate.sh` 在 `plugins/` 下，不在单测发现范围内，故测试放 `.githooks/test_review_gate_agent_plugins.py`，用 `subprocess` 调 Git Bash 的 `bash`（`C:\Program Files\Git\usr\bin\bash.exe`，测试里用 `shutil.which("bash")` 找不到或解析到 `System32` 时 `skipTest` 并给出原因）。每个用例在临时 git 仓库里 `git add` 一个 `.xaml` 文件造出 staged 状态，向脚本 stdin 喂 JSON。

### Task 12: `review-gate.sh --protocol agent-plugins`

**Files:**
- Modify: `plugins/optimus-frontend/hooks/pretooluse/review-gate.sh`
- Create: `.githooks/test_review_gate_agent_plugins.py`

**Interfaces:**
- Consumes: 现有 `mark` 子命令与 `.git/optimus-review-marks/` 目录（不改）。
- Produces: CLI 约定 `review-gate.sh --protocol agent-plugins`（可与现有默认的无参调用共存；`mark` 子命令不受影响）。输出协议见 spec §7.3 表：阻断 = `exit 0` + stdout 单行 JSON `{"decision":"deny","reason":"<文案>"}`；放行/无意见 = `exit 0` 且**无任何输出**。
- Produces: shell 函数 `json_escape()`（转义 `\`、`"`、换行、制表符、回车；其余控制字符不会出现在文案里）。

- [ ] **Step 1: 写失败测试**（类 `TestAgentPluginsProtocol`，辅助 `run_gate(stdin_json, staged=…, marked=…)` 返回 `(returncode, stdout, stderr)`）：
  - `test_deny_when_unreviewed_xaml_and_git_commit`：stdin 为 `{"tool_profile":{"name":"shell","input":{"command":"git commit -m x"}}}`，断言 `returncode == 0`、stdout 经 `json.loads` 得 `decision == "deny"` 且 `reason` 含 `wpf-code-review`
  - `test_deny_reason_roundtrips_special_characters`：staged 文件名含引号、反斜杠、空格与中文（Windows 上不能含 `"` 的文件名则改用 `reason` 里的路径里的反斜杠与中文），`json.loads` 能回读且与 stderr 版（默认协议）文案**逐字相同**——Review Focus 4
  - `test_no_output_when_marked_and_hash_matches`：已 `mark` 后，stdout 为空串、`returncode == 0`；断言 `stdout == ""` 而不是 `"{}"`
  - `test_no_output_when_command_is_not_git_commit`
  - `test_no_output_without_tool_profile`、`test_no_output_for_non_shell_profile`（`name:"file.read"`）、`test_private_fields_alone_are_ignored`（只有 `tool_name`/`tool_input.command` 含 `git commit` 时必须无输出）——Review Focus 5
  - `test_no_output_when_nothing_staged`
  - `test_default_protocol_unchanged`：无参调用仍 `exit 2` + stderr 文案，stdout 为空
  - `test_mark_subcommand_works_with_protocol_flag_absent`（回归）
- [ ] **Step 2: 跑测试确认失败**：`cd .githooks && python -m unittest test_review_gate_agent_plugins -v`，Expected：除「默认协议不变」「mark」外均 FAIL。
- [ ] **Step 3: 实现**：脚本首部解析 `--protocol`（默认 `claude`，未知值 `exit 1` 并打印用法）。保持现有「无 staged 的 xaml 就早退」逻辑在最前（廉价判断，spec §7.3 末条）；`agent-plugins` 分支只用 bash 内置正则从 stdin 提取 `"tool_profile"` 里 `"name":"shell"` 与其 `"command"` 值，**不起 python/jq**；缺 `tool_profile` 或 `name` 非 `shell` → 无输出 `exit 0`。阻断时把现有 stderr 文案收进变量，同一份文案分别走 `json_escape` 输出到 stdout（agent-plugins）或写到 stderr 后 `exit 2`（默认）。
- [ ] **Step 4: 跑测试确认通过**；再在 Git Bash 里 `bash -n plugins/optimus-frontend/hooks/pretooluse/review-gate.sh` 做语法检查。
- [ ] **Step 5: 跑全量单测与门禁**：`python .githooks/run_unit_tests.py`、`python .githooks/run_repository_gates.py`（确认新测试文件被 `repository_inventory` 发现，不触发 `TestRealRepositoryCoverage` 变红）。

### Task 13: 根 `hooks.json`、schema 升 1.1.0、第 12 项门禁

**Files:**
- Create: `plugins/optimus-frontend/hooks.json`（插件根，内容照 spec §7.3 的 JSON）
- Modify: `plugins/optimus-frontend/plugin.json`、`plugins/optimus-frontend/mcp.json`（`$schema` 同升 1.1.0）
- Modify: `.githooks/check_hook_configs.py`（新增 `check_kiro_hooks(plugin_dir) -> list[str]` 并接入 `check_all`/`main`）
- Modify: `.githooks/kiro_component_exclusions.json`（删除 frontend 的 hook 排除项）
- Test: `.githooks/test_check_hook_configs.py`

**Interfaces:**
- Consumes: Task 9 的 `kiro_declared`（它须读到根 `hooks.json` 的事件）。
- Produces: 第 12 项判据（spec §7.4）：事件名 ⊂ `{SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop}`；handler 为闭合对象 `{command, args, extensions}`；`command` 为单 token，裸名或 `./` 相对路径且文件存在不出插件根；`args` 只含 `${PLUGIN_ROOT}`/`${PLUGIN_DATA}` 两种占位符；`hooks.json`、`plugin.json`、`mcp.json`（若存在）`$schema` 版本同为 `1.1.0`。

- [ ] **Step 1: 写失败测试**（`TestKiroHooks`）：合法通过；事件名写成 `Notification` 失败；handler 多出 `matcher`/`timeout` 失败；`command` 含空格失败；`args` 含 `${CLAUDE_PLUGIN_ROOT}` 失败；`./x.sh` 不存在失败；`$schema` 为 1.0.0 而 `plugin.json` 为 1.1.0 失败；`hooks.json` 非法 JSON 报错不抛异常；无根 `hooks.json` 的插件返回 `[]`。
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现** `check_kiro_hooks`，在 `main` 里作为第 12 项独立输出段；失败文案说明「非法 hooks.json 会使整包（含 skills 与 MCP）失效」。
- [ ] **Step 4: 创建根 `hooks.json`，三份清单 `$schema` 升 1.1.0，删除排除表里的 hook 条目**（该条与「已声明」冲突会被 Task 9 的判据拦下，顺序错了会立即红）。
- [ ] **Step 5: 三份 `version` 再升 Minor**（1b 单独发布时 `4.1.0` → `4.2.0`；与 1a 合并时本步省略，1a 的 `4.1.0` 已覆盖）。
- [ ] **Step 6: 跑门禁、单测、`codex_smoke.py` 回归**（同 Task 10 Step 5–6）。Expected：全部通过，Codex 枚举与基线一致（`hooks.json` 在 Codex 侧是未知文件，仍须验证不被抢占）。

### Task 14: 1b 文档与实机验证

**Files:**
- Modify: `plugins/optimus-frontend/hooks/README.md`（写明 `--protocol agent-plugins`、两 harness 共用 `.git/optimus-review-marks/` 且这是有意的、Windows 上 Git Bash 须在 `PATH` 中排在 `System32\bash.exe` 之前）
- Modify: `.claude/rules/hook-conventions.md`（补「Kiro 根 `hooks.json` 与 `--protocol` 约定」）
- Modify: `AGENTS.md`、`.githooks/README.md`、`.githooks/repository_gates.py`（「11 个」→「12 个」逻辑检查）、根 `plugin.json` 的 `description`（删去「Hook 仅 Claude Code 可用」一句）、`README.md`

**Interfaces:**
- Consumes: Task 4b 的 `kiro-cli --version`（写入 README 最低版本）。

- [ ] **Step 1: 文档与计数同步**，再 `grep -rnE "十项|11 个逻辑|十一" AGENTS.md .githooks README.md` 确认无旧数字残留。
- [ ] **Step 2: 实机验收**：重装 frontend，在含 staged `.xaml` 的临时仓库里让 agent 执行 `git commit`，Expected：被 deny 且理由呈现给 agent；执行 `bash …/review-gate.sh mark wpf` 后再提交，Expected：放行。结果追加到 pilot-results 报告。
- [ ] **Step 3: 校验**：同 Task 11 Step 6 的全部命令，Expected：全部通过。

---

## 收尾

### Task 15: 经 commit-cc-plugin 提交并发 PR

**Files:** 全部上述改动 + spec + plan + pilot-results 报告。

- [ ] **Step 1: 提交 spec 与 plan（本次对话立即执行的部分）**：只暂存 `docs/superpowers/specs/2026-12-19-kiro-powers-adaptation-design.md` 与 `docs/superpowers/plans/2026-12-19-kiro-powers-adaptation.md`，type 为 `docs`，经 `commit-cc-plugin` skill、特性分支（建议 `docs/kiro-powers-adaptation-plan`）、PR。该 PR 不改任何插件文件，不触发版本升级。
- [ ] **Step 2: 实现阶段的提交**：Phase 0 的试点文件**不单独提交**，并入 1a；1a、1b 各一个原子 PR（1b 并入时合为一个），分支 `feat/kiro-powers-frontend` 与 `feat/kiro-powers-frontend-hooks`。
- [ ] **Step 3: PR 上的附加验收**：既有六个 required check 全绿且 job 名无变化；`plugin-validate` 对根 `plugin.json` 无新增告警（E1 遗留项）；`new-skill-eval-case` 不应触发（无新 skill）。

---

## Self-Review（已执行）

1. **Spec 覆盖**：§5 清单 → Task 2/10；§6 MCP → Task 4/10；§7 hooks → Task 12–14；§8.3 排除表 → Task 9/10；§9.1 第 1/11/12 项 → Task 6–9、13；§9.1 第 3 点离线 schema 对照 → Task 2 Step 4；§10 E1–E6 → Task 2/3/4/4b/5；§11.1 版本 → Task 10/13；§11.2 文档 → Task 11/14；§12.3 验收 → Task 10、11、14、15。`.kiro/steering/*` 陈旧、`INSTRUCTIONS.md`、Phase 2/3 按 spec **有意不做**。
2. **Step 扫描**：测试步骤给出用例名与关键断言；实现步骤给出签名与判据，不抄函数体。
3. **类型一致**：`check_kiro_root` / `check_kiro_mcp` / `kiro_declared` / `check_kiro_contract` / `check_kiro_hooks`、常量 `KIRO_*`、`make_kiro_plugin` 在各任务中同名同形。
4. **Review Focus**：五条分别落在 Task 7（1、2）、Task 8（3）、Task 12（4、5）。
5. **比例**：plan 约为 spec 的一半长，代码块仅限签名与断言。
6. **已知边界**：E2–E5 的阈值是 spec 的假设值；E2 的样本问句由执行者在 Task 5 编写后写入报告附录，本 plan 不预先写死。
