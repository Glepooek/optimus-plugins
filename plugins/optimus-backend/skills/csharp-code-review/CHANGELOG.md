# Changelog

## [1.8.0] - 2026-12-13

### Added
- 审查清单新增第 11 类「注释与文档」：核对注释是否解释 WHY、公共 API XML 注释是否完整、TODO/HACK/XXX 是否带原因与 issue，以及是否用注释保留旧代码
- 快速初审同步加入「注释与文档」检查项，避免只有完整审查才覆盖注释规范
- 新增 `evals/01-comment-documentation/` 注释审查 eval case，覆盖公共 API XML 注释、WHY 注释、TODO 标记与注释旧代码四类问题

### Changed
- 公共 API 的 XML 注释示例改为多行标签格式，并明确 `<summary>` / `<remarks>` 等标签按标签分行书写

## [1.7.1] - 2026-11-14

### Fixed
- 依 Microsoft Learn 官方文档核对并修正 references 中的事实性错误：`lock` 内 `await` 为 CS1996；typed HttpClient 为 Transient；`Memory<T>` 非 ref struct；MemoryCache `SizeLimit` 须配 `entry.SetSize`；`ConcurrentDictionary` 委托在锁外执行且枚举器非快照；字符串插值不会编译为 StringBuilder；匿名类型为堆上引用类型；`Directory.Build.props` 早期导入故项目属性条件应放 `.targets`；日志参数始终先求值（须 `IsEnabled` 守卫）；序列化器安全清单；MSTest `DataTestMethod` 已不推荐；`dotnet test` 不向上查找、MTP 用 `--project/--solution`

## [1.7.0] - 2026-11-14

### Added
- `references/02-coding-style.md` § 2.1 新增类内成员顺序规则（应该）：字段 → 构造函数 → 属性 → 命令（仅 MVVM / UI）→ 公开方法 → 受保护方法 → 私有方法 → 事件处理方法，并附示例与 § 4 速查行。`#region` 定为可选（可以用、不要求）：依据微软文档仅将其定位为编辑器折叠工具、StyleCop SA1124 将其列为应避免项；规则同时禁止用 region 折叠整齐来代替拆分过大的类
- 新增 `using` 规则：禁止用 `#region` 包裹 `using`、必须移除无用 `using`、排序与 IDE「Remove and Sort Usings」默认一致（`System.*` 优先，其余按字母升序）；大小写次序与 `global using` / `using static` / 别名 `using` 的排序交 IDE 自动整理，审查时不据此判违规（审查只判可目视核对的项，因本 skill 无法运行 IDE）

### Changed
- `test-prompts.json` 删除重写：原三条与新规则无关的用例（命名/拼接、合规 async、async void）换成三条覆盖新规则的用例（乱序 ViewModel 含 region 包 using、合规代码含 region 与 using static/别名 using、async void/.Result/空 catch 回归）
- 反例黑名单新增一条：「修正后的代码」里调整 `using` 时不得丢掉仍被用到的项、不得保留无用项、须按 § 2.1 排序（针对实测中修正稿丢 `using`、多出无用 `using`、排序错误的失误）
- § 2.1 原「成员间保留空行（字段 → 构造函数 → 属性 → 方法）」去掉括号内的顺序说明，改由成员顺序条款统一规定
- § 2.1 原「`using` 置于命名空间之外，`System.*` 优先排序」拆为「置于命名空间之外」与独立的排序条款，排序口径不变（`System.*` 优先），并明确与 IDE 默认一致
- 审查清单 #4 核对要点与快速初审第 4 条同步补充成员顺序（`#region` 可选）与 `using` 要求；快速初审第 4 条补上「无无用 `using`、排序与 IDE 一致」

### Fixed
- `SKILL.md` 流程与 `allowed-tools: Read Grep Glob` 不符：第 2 步原写「用 `git diff`」、第 4 步原写「落盘」，而该 skill 既无 Bash 也无 Write 权限；改为请用户提供 diff/改动清单、报告直接呈现，权限声明不变
- `02-coding-style.md` § 4 成员顺序行原称「违规」，与该条「应该」级不符，改为「偏离建议顺序（应该级）」；§ 2.1/§ 2.2 示例中的单行 `{ }` / `if (...) { throw ...; }` 原违反同文件的 Allman 规则，改为展开写法；§ 1.2 示例 `FileExists` 非动词前缀布尔属性，改为 `HasFile`
- 删除失败表中逐字重复的两行（「严重级别判定存在歧义」「`修正后的代码` 用到 C# 9+ 新语法」各出现过两次），不改变任何规则内容
- § 2.4 与 § 4 速查中 `var` 掩盖类型的示例原以 `object data = GetComplexData();` 作修复写法，而 § 1.2 明令禁止 `data` 这类无意义命名，规则自相矛盾；示例改为 `var report = …` → `OrderReport report = …`，与 § 2.4 已有示例一致
- § 2.1 把 `using` 示例与成员顺序示例塞在同一代码块，两个主题混在一起，拆成两个代码块；`using` 排序条款原写「其余按字母升序」又写「大小写次序不判违规」，两处口径冲突，前者补上「大小写次序以 IDE 为准」；§ 2.3 示例 `string result = ""` 与 § 2.4「类型从右侧可见时用 `var`」冲突，改为 `var result = ""`
- § 2.3 ❌/✅ 示例同在一个代码块且都声明 `var result`（同作用域会重复声明），拆为两个代码块；§ 2.1 成员顺序示例补上受保护方法，与类别清单一致；`SKILL.md` 审查清单第 2 行 `\|\|` 转义以免破坏表格列；清单 #4 与快速初审第 4 条的核对要点缩短，语义不变

## [1.6.2] - 2026-10-30

### Changed
- 插件目录重命名：`optimus-backend-plugin` → `optimus-backend`，本 skill 正文中的调用前缀与路径引用同步更新

## [1.5.5] - 2026-08-29

### Fixed
- 权威参考的两处 Markdown 链接目标随知识库领域元数据文件改名同步：`knowledge-base/csharp/00-README.md` → `README.md`。不改会成为坏链

## [1.5.4] - 2026-08-28

### Fixed
- 审查清单 #8/#9/#10 的 `§ 章节号` 引用补上标题文本（如 `§ 1` → `§ 1. 失败表达`）。裸章节号在规范文件重编号后会静默指向别的内容且无法被自动校验，补标题后可由 `knowledge-base-maintain` 的 `check_refs.py` 交叉校验

## [1.5.3] - 2026-08-27

### Fixed
- 审查清单的 knowledge-base 引用路径同步知识库目录调整：`NN-*.md` → `rules/NN-*.md`（知识库 2.0.0 将各领域规范文件迁入 `<domain>/rules/`，旧路径已失效）

## [1.5.2] - 2026-08-23

### Changed
- 审查清单合并原 #2「类型使用」与 #4「逻辑运算符与判空」两行（同引用 `02-coding-style.md` § 2.2，重复引用同一依据）为一行「类型、运算符与判空」，11 类精简为 10 类，后续编号及快速初审引用同步顺移

## [1.5.1] - 2026-08-22

### Changed
- 范围护栏"先定边界再扫描"升级为 🔴 CHECKPOINT：确需全仓扫描时须用户明确同意，默认不擅自扩大到全仓（检查点显性视觉标记）

## [1.5.0] - 2026-08-22

### Added
- 输入模式扩展：从纯粘贴审查升级为「粘贴 + 扫描本地代码库」，支持用 Glob/Grep 定位待审项目文件（frontmatter 的 compatibility 与 allowed-tools 同步更新为 Read Grep Glob）
- 审查流程新增「确定审查范围」步骤：按「明确指定 → 模块定位 → git diff 改动 → 单点兜底」四层优先级从窄到宽收敛，除非用户明确要求否则不越过当前层级
- 新增「范围护栏」章节：先定边界再扫描、单次审查文件数可控、范围写进报告，避免无边界全仓扫描导致报告失控
- 审查流程第 4 步生成报告时要求"审查摘要"注明实际覆盖范围（文件/目录）

## [1.4.2] - 2026-08-22

### Changed
- 概述改为指向团队 `knowledge-base/csharp/` 规范集，与"Microsoft 官方文档降级为背景"的定位对齐
- 审查流程重构：加入档位决策分支（时间紧走快速初审 / 全面走完整 11 类），原「快速审查清单」改名「快速初审」并标注覆盖子集与升级路径

### Fixed
- 权威参考中 `knowledge-base/csharp/README.md` 坏链修复为 `00-README.md`

## [1.4.1] - 2026-08-22

### Changed
- 审查清单 12 类别合并为 11 行引用表，改为引用 `knowledge-base/csharp/` 规范条款，不再自建重复规则文本
- 删除与审查清单重复的"常见违规速查表"整节
- 权威参考改为以 `knowledge-base/csharp/` 为团队规范准绳，Microsoft 官方文档降级为背景参考

## [1.4.0] - 2026-07-08

### Added
- fallback 表新增一行：修正代码用到 C# 9+ 新语法时须注明所需最低版本，无法确认用户项目 langVersion 时提供兼容旧版本的替代写法（此前完全没有覆盖此风险，若用户项目是 .NET 6 及更早，照搬修正代码会编译不通过）

## [1.3.0] - 2026-07-08

### Added
- 新增「⛔ 不要做什么（反例黑名单）」章节，6 条反模式（编造违规凑数、只查风格忽视健壮性、severity 凭直觉判定、臆测不完整代码、省略修正代码、过度严格化）

## [1.2.0] - 2026-07-08

### Added
- 报告格式后新增「触发条件/一线处理/仍失败兜底」fallback 表，覆盖未提供代码、代码不完整、非 C# 代码、零违规、严重级别判定歧义五种边界场景
- 明确严重级别判定原则：会导致 bug/崩溃/安全漏洞 → 🔴，仅影响可维护性/风格 → 🟡（解决实测中"公共字段未封装"判级不一致的问题）

## [1.1.0] - 2026-07-08

### Added
- 新增第 12 类审查类别「API 设计与健壮性」：异常处理语义统一、取消令牌传播、隐式依赖契约说明、异常不能被静默吞没
- 速查表补充异常吞没、缺少取消令牌两条常见违规
- 快速审查清单补充健壮性检查项

## [1.0.0] - 2026-07-08

### Added
- 初始版本纳入版本管理（此前 SKILL.md 缺少 `version` frontmatter 字段和 CHANGELOG.md）
