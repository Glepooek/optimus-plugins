import contextlib
import io
import json
from collections import Counter
import os
import subprocess
import pathlib
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import codex_smoke  # noqa: E402
from codex_smoke import (  # noqa: E402
    expected_codex_hooks,
    expected_skill_ids,
    hooks_problems,
    local_plugin_names,
    mcp_problems,
    missing_skill_ids,
    rendered_text,
    require_isolated_codex_home,
)


class TestCodexSmoke(unittest.TestCase):
    def test_rendered_text_decodes_escaped_newlines(self):
        out = json.dumps([{"content": [{"text": "x\n- p:a: desc"}]}])
        self.assertIn("\n- p:a: desc", rendered_text(out))

    def test_missing_skill_detected(self):
        self.assertEqual(missing_skill_ids("\n- p:a: d", {"p:a", "p:b"}), ["p:b"])

    def test_mention_in_other_description_does_not_count(self):
        self.assertEqual(missing_skill_ids("\n- p:a: 先调用 p:b 再继续", {"p:a", "p:b"}), ["p:b"])

    def test_mcp_expected_and_forbidden(self):
        out = json.dumps([{"name": "avalonia-docs"}, {"name": "mastergo-magic-mcp"}])
        problems = mcp_problems(out, {"avalonia-docs", "microsoft-learn"}, {"mastergo-magic-mcp"})
        self.assertTrue(any("microsoft-learn" in p for p in problems))
        self.assertTrue(any("mastergo-magic-mcp" in p for p in problems))

    def test_codex_home_unset_refused(self):
        self.assertIsNotNone(require_isolated_codex_home({}))

    def test_codex_home_user_default_refused(self):
        self.assertIsNotNone(require_isolated_codex_home({"CODEX_HOME": str(pathlib.Path.home() / ".codex")}))

    def test_codex_home_temp_accepted(self):
        self.assertIsNone(require_isolated_codex_home({"CODEX_HOME": tempfile.mkdtemp()}))

    def test_expected_skill_ids_real_repo(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        ids = expected_skill_ids(root)
        self.assertEqual(len(ids), len(list(root.glob("plugins/*/skills/*/SKILL.md"))))
        self.assertIn("optimus-devops:dotnet-diagnose-triage", ids)

    def test_local_plugin_names_real_repo(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        self.assertEqual(len(local_plugin_names(root)), 9)

    def test_expected_codex_hooks_real_repo(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        expected, problems = expected_codex_hooks(root)
        self.assertEqual(problems, [])
        self.assertEqual(expected, Counter({
            ("optimus-backend@optimus-plugins", "preToolUse"): 1,
            ("optimus-frontend@optimus-plugins", "preToolUse"): 1,
            ("optimus-devops@optimus-plugins", "preToolUse"): 1,
        }))

    def test_hooks_problems_detects_missing_extra_and_warnings(self):
        expected = Counter({("p@m", "preToolUse"): 1})
        good = json.dumps({"data": [{"warnings": [], "hooks": [
            {"source": "plugin", "pluginId": "p@m", "eventName": "preToolUse"}]}]})
        self.assertEqual(hooks_problems(good, expected), [])
        missing = json.dumps({"data": [{"warnings": [], "hooks": []}]})
        self.assertTrue(any("缺少 Codex hook" in p for p in hooks_problems(missing, expected)))
        extra = json.dumps({"data": [{"warnings": [], "hooks": [
            {"source": "plugin", "pluginId": "p@m", "eventName": "preToolUse"},
            {"source": "plugin", "pluginId": "p@m", "eventName": "stop"}]}]})
        self.assertTrue(any("出现未声明的 Codex hook" in p for p in hooks_problems(extra, expected)))
        warned = json.dumps({"data": [{"warnings": ["bad hook"], "hooks": [
            {"source": "plugin", "pluginId": "p@m", "eventName": "preToolUse"}]}]})
        self.assertTrue(any("hooks/list 警告" in p for p in hooks_problems(warned, expected)))
        self.assertTrue(any("无法解析" in p for p in hooks_problems("not json", expected)))


class TestMainMalformedOutput(unittest.TestCase):
    def _valid_hooks_cp(self, root):
        expected, _ = expected_codex_hooks(root)
        hooks = [
            {"source": "plugin", "pluginId": pid, "eventName": event, "enabled": True}
            for (pid, event), count in expected.items() for _ in range(count)
        ]
        return subprocess.CompletedProcess(
            [], 0, json.dumps({"data": [{"cwd": str(root), "hooks": hooks,
                                         "warnings": [], "errors": []}]}), "")

    def _run_main(self, fake, hooks_cp=None):
        root = pathlib.Path(__file__).resolve().parent.parent
        env = {"CODEX_HOME": tempfile.mkdtemp()}
        out = io.StringIO()
        if hooks_cp is None:
            hooks_cp = self._valid_hooks_cp(root)
        with unittest.mock.patch.dict(os.environ, env),                 unittest.mock.patch.object(codex_smoke.shutil, "which", return_value="codex"),                 unittest.mock.patch.object(codex_smoke, "_run", side_effect=fake),                 unittest.mock.patch.object(codex_smoke, "_appserver_hooks_list", return_value=hooks_cp),                 contextlib.redirect_stdout(out):
            rc = codex_smoke.main(["codex_smoke.py", str(root)])
        return rc, out.getvalue()

    @staticmethod
    def _cp(stdout="", rc=0):
        return subprocess.CompletedProcess([], rc, stdout=stdout, stderr="")

    def test_missing_cli_reported_as_cli_install(self):
        out = io.StringIO()
        with unittest.mock.patch.dict(os.environ, {"CODEX_HOME": tempfile.mkdtemp()}), \
                unittest.mock.patch.object(codex_smoke.shutil, "which", return_value=None), \
                contextlib.redirect_stdout(out):
            rc = codex_smoke.main(["codex_smoke.py", "."])
        self.assertEqual(rc, 1)
        self.assertIn("[cli-install]", out.getvalue())

    def test_failed_add_not_reported_twice(self):
        first = codex_smoke.local_plugin_names(pathlib.Path(__file__).resolve().parent.parent)[0]

        def fake(codex, *args):
            if args[:2] == ("plugin", "add") and args[2].startswith(first + "@"):
                return self._cp(rc=1)
            if args[:2] == ("plugin", "list"):
                return self._cp(json.dumps({"installed": []}))
            return self._cp("[]")
        rc, out = self._run_main(fake)
        self.assertEqual(rc, 1)
        self.assertEqual(sum(1 for ln in out.splitlines() if ln.startswith(f"[plugin-install] {first}:")), 1)

    def test_non_json_mcp_list_categorized_and_later_checks_run(self):
        def fake(codex, *args):
            if args[:2] == ("mcp", "list"):
                return self._cp("not json")
            if args[:2] == ("plugin", "list"):
                return self._cp(json.dumps({"installed": []}))
            if args[:2] == ("debug", "prompt-input"):
                return self._cp("also not json")
            return self._cp("{}")
        rc, out = self._run_main(fake)
        self.assertEqual(rc, 1)
        self.assertIn("[mcp-enumeration]", out)
        self.assertIn("[skill-visibility]", out)
        self.assertIn("[plugin-install]", out)

    def test_wrong_shape_plugin_list_categorized(self):
        def fake(codex, *args):
            if args[:2] == ("plugin", "list"):
                return self._cp("[1, 2]")
            if args[:2] == ("mcp", "list"):
                return self._cp("{}")
            return self._cp("[]")
        rc, out = self._run_main(fake)
        self.assertEqual(rc, 1)
        self.assertIn("[plugin-install] plugin list 输出无法解析", out)
        self.assertIn("[mcp-enumeration]", out)


    def test_missing_codex_hook_categorized(self):
        def fake(codex, *args):
            if args[:2] == ("plugin", "list"):
                return self._cp(json.dumps({"installed": []}))
            if args[:2] == ("mcp", "list"):
                return self._cp("[]")
            return self._cp("{}")
        empty_hooks = subprocess.CompletedProcess(
            [], 0, json.dumps({"data": [{"warnings": [], "hooks": []}]}), "")
        rc, out = self._run_main(fake, hooks_cp=empty_hooks)
        self.assertEqual(rc, 1)
        self.assertIn("[hook-enumeration]", out)
        self.assertIn("缺少 Codex hook", out)

    def test_hooks_list_failure_categorized(self):
        def fake(codex, *args):
            if args[:2] == ("plugin", "list"):
                return self._cp(json.dumps({"installed": []}))
            if args[:2] == ("mcp", "list"):
                return self._cp("[]")
            return self._cp("{}")
        failed = subprocess.CompletedProcess([], 124, "", "hooks/list 超时")
        rc, out = self._run_main(fake, hooks_cp=failed)
        self.assertEqual(rc, 1)
        self.assertIn("[hook-enumeration] hooks/list 失败", out)


class TestRunFailureCategorization(unittest.TestCase):
    def test_timeout_becomes_nonzero_result(self):
        exc = subprocess.TimeoutExpired(["codex"], 120)
        with unittest.mock.patch.object(codex_smoke.subprocess, "run", side_effect=exc):
            r = codex_smoke._run("codex", "mcp", "list")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("超时", r.stderr)

    def test_oserror_becomes_nonzero_result(self):
        with unittest.mock.patch.object(codex_smoke.subprocess, "run", side_effect=OSError("boom")):
            r = codex_smoke._run("codex", "mcp", "list")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("boom", r.stderr)


if __name__ == "__main__":
    unittest.main()
