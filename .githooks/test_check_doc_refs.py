#!/usr/bin/env python3
"""check_doc_refs.py 的单元测试。

重点在**不误报**：一个会误报的门禁会被逐步加白名单直到形同虚设。故每个
「不该报」的形态都有用例锁住——占位符、通配、别的目录下的同名子路径、
历史记录、通用示例领域。
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_doc_refs as gate  # noqa: E402


class Fixture:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def write(self, rel, text):
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target

    def problems(self):
        return gate.check_repo(self.root)[1]

    def close(self):
        self._tmp.cleanup()


class GateTestCase(unittest.TestCase):
    def setUp(self):
        self.f = Fixture()

    def tearDown(self):
        self.f.close()

    def assertNoProblem(self):
        self.assertEqual(self.f.problems(), [], "不该报出任何违规")

    def assertOneProblem(self, needle):
        problems = self.f.problems()
        self.assertEqual(len(problems), 1, f"应恰好 1 条，实得 {problems}")
        self.assertIn(needle, problems[0])


class TestCleanDocs(GateTestCase):
    def test_existing_plugin_path_passes(self):
        self.f.write("plugins/alpha/skills/s/SKILL.md", "# s\n")
        self.f.write("README.md", "见 `plugins/alpha/skills/s/SKILL.md` 与 `plugins/alpha/`。\n")
        self.assertNoProblem()

    def test_existing_plugin_dir_with_trailing_slash_passes(self):
        self.f.write("plugins/alpha/SKILL.md", "# a\n")
        self.f.write("AGENTS.md", "目录：`plugins/alpha/`。\n")
        self.assertNoProblem()

    def test_no_docs_passes(self):
        self.assertNoProblem()


class TestDetectsMissingPaths(GateTestCase):
    def test_missing_plugin_reported(self):
        self.f.write("README.md", "旧插件 `plugins/ghost` 已废弃。\n")
        self.assertOneProblem("plugins/ghost")

    def test_missing_nested_file_in_existing_plugin_reported(self):
        self.f.write("plugins/alpha/skills/s/SKILL.md", "# s\n")
        self.f.write(
            ".claude/rules/x.md",
            "参考 `plugins/alpha/skills/missing/ARCHITECTURE.md`。\n")
        self.assertOneProblem("plugins/alpha/skills/missing/ARCHITECTURE.md")

    def test_report_includes_file_and_line(self):
        self.f.write("README.md", "第一行\n第二行 `plugins/ghost`\n")
        problems = self.f.problems()
        self.assertEqual(len(problems), 1)
        self.assertIn("README.md:2", problems[0])

    def test_duplicate_token_on_same_line_reported_once(self):
        self.f.write("README.md", "`plugins/ghost` 与 plugins/ghost 都缺失\n")
        self.assertOneProblem("plugins/ghost")

    def test_kiro_steering_scanned(self):
        self.f.write(".kiro/steering/plugins.md", "旧插件 `plugins/ghost`。\n")
        self.assertOneProblem("plugins/ghost")


class TestNoFalsePositive(GateTestCase):
    def test_globs_and_placeholders_skipped(self):
        self.f.write(
            "README.md",
            "`plugins/*/`、`plugins/*/skills/*/SKILL.md`、`plugins/<plugin>/`、"
            "`plugins/{plugin-name}/skills/`、`plugins/alpha/skills/<name>/SKILL.md`。\n")
        self.assertNoProblem()

    def test_parent_dir_subpaths_skipped(self):
        self.f.write(
            "README.md",
            "缓存位于 `~/.claude/plugins/marketplace/optimus-plugins`，"
            "Codex 入口在 `.agents/plugins/marketplace.json`。\n")
        self.assertNoProblem()

    def test_historical_records_excluded(self):
        self.f.write(".claude/skills/x/CHANGELOG.md", "迁移自 `plugins/old`。\n")
        self.f.write(".claude/skills/x/known-issues.md", "曾引用 `plugins/old`。\n")
        self.f.write(".claude/skills/x/SKILL.md", "见 `plugins/alpha`。\n")
        self.f.write("plugins/alpha/SKILL.md", "# a\n")
        self.assertNoProblem()

    def test_plugin_system_domain_examples_excluded(self):
        self.f.write(
            "knowledge-base/claude-code-plugin-system/rules/04-plugin-sources.md",
            "示例：`plugins/my-plugin`、`plugins/terraform-helpers`。\n")
        self.assertNoProblem()

    def test_non_plugin_domain_scanned(self):
        self.f.write("knowledge-base/tools/README.md", "见 `plugins/ghost`。\n")
        self.assertOneProblem("plugins/ghost")


if __name__ == "__main__":
    unittest.main()
