# 产品概览

## 产品定位

Optimus 官方 Claude Code 插件仓库（optimus-plugins），为企业开发团队提供完整的 AI 辅助开发工具链。通过 Claude Code 插件机制，将前端/后端开发、测试QA、产品文档、飞书集成、Office文档处理、CI/CD、MCP服务等能力以 Skills 形式交付。

**同时支持 Claude Code 与 OpenAI Codex 双 harness**，核心交付物为 Markdown 格式的 SKILL.md 文件和配置文件。

## 目标用户

- Optimus 公司内部开发团队
- 使用 Claude Code 的全栈开发者
- 需要标准化开发流程的企业团队

## 核心价值

1. **标准化开发流程** — 通过 Skills 固化最佳实践，确保团队输出一致性
2. **全生命周期覆盖** — 从需求(PRD)→开发(前后端)→测试(QA)→交付(CI/CD)
3. **企业级集成** — 飞书文档、MCP服务、Jenkins流水线等企业工具深度整合
4. **智能会话增强** — 使用技巧自动轮播，持续提升团队 Claude Code 使用水平
5. **双 harness 支持** — 单一真源，Claude Code 与 Codex 共用同一份 skill 正文

## 仓库版本

- 集合版本：见 `.claude-plugin/marketplace.json` 的顶层 `version`（仅记录集合里有哪些插件、仅在增删插件时升，**不是任何插件的版本来源**）
- 每插件版本：见 `plugins/<plugin>/.claude-plugin/plugin.json` 与 `.codex-plugin/plugin.json`（两份同步同值）
- Skill 版本：见各 `SKILL.md` 的 `metadata.version`

## 许可证

MIT License

## 重要约束

- **SKILL.md 是唯一真源**：只改 `plugins/*/skills/*/SKILL.md`，不为 Codex 维护副本
- **跨插件无重复 skills**：新功能前先确认无跨插件重叠
- **Skills 可相互引用**：子 skill 用相对路径，跨插件用绝对命名空间
- **复合 skills 很少见**：仅在 3 个以上阶段且每阶段 >200 行时使用
- **上线前自检是否配对**：这个 skill 是引导器还是传感器？有没有配对的另一半？
- **引入新工具前先查已有记录**：新增依赖前先检索 `knowledge-base/tools/`
