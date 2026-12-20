"""Codex 零凭据安装冒烟（CI 专用）。

1. CI 专用：只在 ci.yml 的 plugin-validate job 里跑，不调用模型、不需要任何凭据。
2. 不进 repository_gates.py：它要联网装 CLI，违反「门禁只读工作树」约定，
   因此也不计入门禁项数。
3. `codex debug prompt-input` 与 `codex app-server` 的 `hooks/list` 都是调试/实验面
   而非公开契约：CLI 升级时先复核 rendered_text 的解析、"- <plugin>:<skill>: "
   列表项前缀，以及 hooks/list 的返回结构。

用法：CODEX_HOME=<隔离目录> python .githooks/codex_smoke.py <仓库根>
"""
from __future__ import annotations

import json
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Mapping

MARKETPLACE = "optimus-plugins"


def local_plugin_names(repo_root: Path) -> list[str]:
    data = json.loads((repo_root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    return [
        p["name"]
        for p in data.get("plugins", [])
        if isinstance(p.get("source"), dict) and p["source"].get("source") == "local"
    ]


def _frontmatter_name(text: str) -> str | None:
    m = re.match(r"\ufeff?---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return None
    nm = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.M)
    return nm.group(1).strip("\"'") if nm else None


def expected_skill_ids(repo_root: Path) -> set[str]:
    ids: set[str] = set()
    for skill in repo_root.glob("plugins/*/skills/*/SKILL.md"):
        name = _frontmatter_name(skill.read_text(encoding="utf-8"))
        if name:
            ids.add(f"{skill.parts[-4]}:{name}")
    return ids


def rendered_text(prompt_input_stdout: str) -> str:
    parts: list[str] = []

    def walk(node):
        if isinstance(node, str):
            parts.append(node)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(json.loads(prompt_input_stdout))
    return "\n".join(parts)


def missing_skill_ids(rendered: str, expected: set[str]) -> list[str]:
    return sorted(i for i in expected if f"\n- {i}: " not in rendered)


def mcp_problems(mcp_list_stdout: str, expected: set[str], forbidden: set[str]) -> list[str]:
    names = {e.get("name") for e in json.loads(mcp_list_stdout)}
    problems = [f"缺少期望的 MCP: {n}" for n in sorted(expected - names)]
    problems += [f"出现禁止的 MCP: {n}" for n in sorted(forbidden & names)]
    return problems


def _event_camel(name: str) -> str:
    return name[:1].lower() + name[1:] if name else name


def expected_codex_hooks(repo_root: Path) -> tuple[Counter, list[str]]:
    """按插件 .codex-plugin/plugin.json 的 hooks 文件统计期望的 (pluginId, eventName)。"""
    expected: Counter = Counter()
    problems: list[str] = []
    for plugin in local_plugin_names(repo_root):
        plugin_dir = repo_root / "plugins" / plugin
        manifest_f = plugin_dir / ".codex-plugin" / "plugin.json"
        try:
            manifest = json.loads(manifest_f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problems.append(f"{plugin}: 无法读取 .codex-plugin/plugin.json: {exc}")
            continue
        hooks_rel = manifest.get("hooks") if isinstance(manifest, dict) else None
        if hooks_rel is None:
            continue
        if not isinstance(hooks_rel, str):
            problems.append(f"{plugin}: hooks 不是文件路径字符串")
            continue
        hooks_f = (plugin_dir / hooks_rel).resolve()
        try:
            hooks_f.relative_to(plugin_dir.resolve())
        except ValueError:
            problems.append(f"{plugin}: hooks 路径越界: {hooks_rel}")
            continue
        try:
            data = json.loads(hooks_f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problems.append(f"{plugin}: 无法读取 hooks 文件 {hooks_rel}: {exc}")
            continue
        events = data.get("hooks") if isinstance(data, dict) else None
        if not isinstance(events, dict):
            problems.append(f"{plugin}: {hooks_rel} 缺顶层 hooks 对象")
            continue
        for event, groups in events.items():
            count = 0
            if isinstance(groups, list):
                for group in groups:
                    if isinstance(group, dict) and isinstance(group.get("hooks"), list):
                        count += len(group["hooks"])
            expected[(f"{plugin}@{MARKETPLACE}", _event_camel(event))] += count
    return expected, problems


def hooks_problems(hooks_list_stdout: str, expected: Counter) -> list[str]:
    """校验 hooks/list 返回的 result 与期望的 (pluginId, eventName) 计数一致。"""
    try:
        payload = json.loads(hooks_list_stdout)
    except (ValueError, TypeError) as exc:
        return [f"hooks/list 输出无法解析: {exc!r}"]
    if isinstance(payload, dict) and "result" in payload and isinstance(payload["result"], dict):
        payload = payload["result"]
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, list):
        return ["hooks/list 输出缺 data 数组"]

    expected_plugins = {plugin_id for plugin_id, _ in expected}
    local_suffix = f"@{MARKETPLACE}"
    actual: Counter = Counter()
    problems: list[str] = []
    for entry in data:
        if not isinstance(entry, dict):
            continue
        for warning in entry.get("warnings") or []:
            problems.append(f"hooks/list 警告: {warning}")
        for hook in entry.get("hooks") or []:
            if not isinstance(hook, dict):
                continue
            if hook.get("source") != "plugin":
                continue
            plugin_id = hook.get("pluginId")
            if plugin_id not in expected_plugins and not (
                    isinstance(plugin_id, str) and plugin_id.endswith(local_suffix)):
                continue
            actual[(plugin_id, hook.get("eventName"))] += 1
    for (plugin_id, event), count in sorted((expected - actual).items()):
        problems.append(f"缺少 Codex hook: {plugin_id} {event}（期望 {count} 个）")
    for (plugin_id, event), count in sorted((actual - expected).items()):
        problems.append(
            f"出现未声明的 Codex hook: {plugin_id} {event}（多出 {count} 个）")
    return problems


def _appserver_hooks_list(codex: str, repo_root: Path, timeout: int = 120) -> subprocess.CompletedProcess:
    """启动隔离的 codex app-server，发送 initialize + hooks/list，返回 result JSON。"""
    args = [codex, "app-server"]
    try:
        proc = subprocess.Popen(
            args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1,
        )
    except OSError as exc:
        return subprocess.CompletedProcess(args, 127, "", f"无法执行: {exc}")

    lines: queue.Queue = queue.Queue()

    def reader(stream, name):
        for line in stream:
            lines.put((name, line))
        lines.put((name, None))

    threading.Thread(target=reader, args=(proc.stdout, "out"), daemon=True).start()
    threading.Thread(target=reader, args=(proc.stderr, "err"), daemon=True).start()
    stderr_lines: list[str] = []

    def send(obj):
        proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        proc.stdin.flush()

    def wait_id(target_id: int):
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                name, line = lines.get(timeout=max(0.1, deadline - time.time()))
            except queue.Empty:
                break
            if name == "err":
                if line is None:
                    continue
                stderr_lines.append(line)
                continue
            if line is None:
                break
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if obj.get("id") == target_id:
                return obj
        return None

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"clientInfo": {"name": "codex-smoke", "version": "0.1.0"}}})
        if wait_id(1) is None:
            return subprocess.CompletedProcess(
                args, 124, "", "initialize 超时或无响应" + "".join(stderr_lines))
        send({"jsonrpc": "2.0", "id": 2, "method": "hooks/list",
              "params": {"cwds": [str(repo_root)]}})
        response = wait_id(2)
        if response is None:
            return subprocess.CompletedProcess(
                args, 124, "", "hooks/list 超时或无响应" + "".join(stderr_lines))
        return subprocess.CompletedProcess(
            args, 0, json.dumps(response.get("result", {}), ensure_ascii=False),
            "".join(stderr_lines))
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def require_isolated_codex_home(env: Mapping[str, str]) -> str | None:
    value = env.get("CODEX_HOME", "")
    if not value.strip():
        return "CODEX_HOME 未设置：拒绝在用户真实 ~/.codex 上运行冒烟"
    if Path(value).resolve() == (Path.home() / ".codex").resolve():
        return "CODEX_HOME 指向用户真实 ~/.codex：拒绝运行冒烟"
    return None


def _run(codex: str, *args: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            [codex, *args], capture_output=True, text=True, encoding="utf-8", timeout=120
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess([codex, *args], 124, "", "命令超时（120s）")
    except OSError as exc:
        return subprocess.CompletedProcess([codex, *args], 127, "", f"无法执行: {exc}")


def main(argv: list[str]) -> int:
    import os

    root = Path(argv[1]).resolve()
    err = require_isolated_codex_home(os.environ)
    if err:
        print(err, file=sys.stderr)
        return 1
    Path(os.environ["CODEX_HOME"]).mkdir(parents=True, exist_ok=True)
    codex = shutil.which("codex")
    if not codex:
        print("[cli-install] 找不到 codex 可执行文件")
        return 1

    failures: dict[str, list[str]] = {"plugin-install": [], "skill-visibility": [], "mcp-enumeration": [], "hook-enumeration": []}
    plugins = local_plugin_names(root)

    r = _run(codex, "plugin", "marketplace", "add", str(root), "--json")
    if r.returncode != 0:
        failures["plugin-install"].append(f"marketplace add 失败: {r.stderr.strip()}")
    add_failed: set[str] = set()
    for p in plugins:
        r = _run(codex, "plugin", "add", f"{p}@{MARKETPLACE}", "--json")
        if r.returncode != 0:
            add_failed.add(p)
            failures["plugin-install"].append(f"{p}: {r.stderr.strip()}")

    r = _run(codex, "plugin", "list", "--json")
    if r.returncode != 0:
        failures["plugin-install"].append(f"plugin list 失败: {r.stderr.strip()}")
    else:
        try:
            enabled = {
                e.get("name")
                for e in json.loads(r.stdout).get("installed", [])
                if e.get("installed") and e.get("enabled")
            }
        except (ValueError, AttributeError, TypeError) as exc:
            failures["plugin-install"].append(f"plugin list 输出无法解析: {exc!r}")
        else:
            for p in plugins:
                if p not in enabled and p not in add_failed:
                    failures["plugin-install"].append(f"{p}: 未安装或未启用")

    mcp_cfg = json.loads((root / "plugins/optimus-frontend/.codex-mcp.json").read_text(encoding="utf-8"))
    expected_mcp = set(mcp_cfg["mcpServers"])
    excl = json.loads((root / ".githooks/codex_component_exclusions.json").read_text(encoding="utf-8"))
    forbidden_mcp = {e["id"] for e in excl["exclusions"] if e.get("kind") == "mcp-server"}

    r = _run(codex, "mcp", "list", "--json")
    if r.returncode != 0:
        failures["mcp-enumeration"].append(f"mcp list 失败: {r.stderr.strip()}")
    else:
        try:
            failures["mcp-enumeration"] += mcp_problems(r.stdout, expected_mcp, forbidden_mcp)
        except (ValueError, AttributeError, TypeError) as exc:
            failures["mcp-enumeration"].append(f"mcp list 输出无法解析: {exc!r}")

    expected_hooks, hook_parse_problems = expected_codex_hooks(root)
    failures["hook-enumeration"] += hook_parse_problems
    if not hook_parse_problems:
        r = _appserver_hooks_list(codex, root)
        if r.returncode != 0:
            failures["hook-enumeration"].append(f"hooks/list 失败: {r.stderr.strip()}")
        else:
            failures["hook-enumeration"] += hooks_problems(r.stdout, expected_hooks)

    expected_skills = expected_skill_ids(root)
    r = _run(codex, "debug", "prompt-input", "x")
    if r.returncode != 0:
        failures["skill-visibility"].append(f"prompt-input 失败: {r.stderr.strip()}")
    else:
        try:
            failures["skill-visibility"] += [
                f"skill 不可见: {i}" for i in missing_skill_ids(rendered_text(r.stdout), expected_skills)
            ]
        except (ValueError, AttributeError, TypeError) as exc:
            failures["skill-visibility"].append(f"prompt-input 输出无法解析: {exc!r}")

    bad = False
    for cat, items in failures.items():
        for item in items:
            bad = True
            print(f"[{cat}] {item}")
    if bad:
        return 1
    print(f"Codex 冒烟通过：{len(plugins)} 插件 / {len(expected_skills)} skill / {len(expected_mcp)} MCP / {sum(expected_hooks.values())} hook")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
