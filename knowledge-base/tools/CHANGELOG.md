## [1.1.2] - 2026-12-20

### Changed
- `reference/codex-cli.md` 更新至 0.179.0：记录插件级 hooks 加载与 `/hooks` 信任流程、PreToolUse 输入/阻断契约、Windows `commandWindows` 包装，以及 `Notification` 被静默忽略等限制；索引摘要同步更新

## [1.1.1] - 2026-12-20

### Changed
- `reference/lark-cli.md` 与索引摘要中已不存在的 `optimus-feishu-plugin` 改为指向 `optimus-qa` 的飞书项目 skills

## [1.1.0] - 2026-11-28

### Added
- 新增 Codex CLI 条目（`tools.ref.codex-cli`）：0.172.0 的安装方式、已验证行为与限制、本仓使用位置

## [1.0.2] - 2026-10-30

### Changed
- GitHub CLI 条目备注删去“已从 旧 MCP 插件 移除”一句（该插件已删除）

## [1.0.1] - 2026-10-30

### Changed
- Build MCP 条目备注中的插件名 `optimus-avalonia` 改为 `optimus-frontend`（该插件已并入 frontend）

## [1.0.0] - 2026-09-19

### Added
- 新建 `tools` 领域，从根目录 `tools.md` 迁入 8 条工具条目：GitHub MCP Server、Playwright MCP、Build MCP、GitHub CLI、Apifox CLI、Playwright CLI、lark-cli、MarkItDown。每个工具改为独立 `reference` 条目，原 5 个固定分类（Skill/MCP/CLI/Agent/Plugin）改为 `tags` 数组承载，不再互斥
