#!/usr/bin/env python3
"""校验活跃文档里的 `plugins/...` 路径引用仍然解析得到。

## 为什么需要这个检查

`docs/` 之外的项目文档（`README.md`、`AGENTS.md`、`.githooks/README.md`、`.claude/rules/`、
`.claude/skills/`、`.kiro/steering/`、`knowledge-base/`）会引用插件目录与其中文件。插件或文件被删除、
改名后，正文里的路径不会报错——读者与后续 agent 会按图索骥找不到东西。
`check_refs.py` 只校验 knowledge-base 的 `file#anchor` 引用，`check_plugin_self_contained.py`
只校验插件内的越界引用，都不覆盖这种「仓库文档指向不存在的插件路径」形态。

## 判据边界（为什么只查这个形态）

- 只认显式的 `plugins/<slug>...` 路径，不猜裸名称（正文只写插件名的引用不在射程内）
- 含占位符或通配（`<>{}*[]`、`..`）的 token 跳过——模板不是真实路径
- `plugins/` 前一个字符是 `/` 的不算（`~/.claude/plugins/...`、`.agents/plugins/...`
  是别的目录下的同名子路径）
- 排除 `docs/`（历史记录）、`CHANGELOG.md`、`known-issues*.md`（历史事实，不追改）
- 排除 `knowledge-base/claude-code-plugin-system/`——该领域描述外部 Claude Code
  插件系统，正文里的 `plugins/cache`、`plugins/my-plugin` 等是通用示例，不是本仓路径

用法：
    python check_doc_refs.py          # 从脚本位置推出仓库根
    python check_doc_refs.py <root>   # 指定仓库根
"""
import re
import sys
from pathlib import Path

DOC_PATTERNS = (
    "README.md",
    "AGENTS.md",
    ".githooks/README.md",
    ".claude/rules/**/*.md",
    ".claude/skills/**/*.md",
    ".kiro/steering/**/*.md",
    "knowledge-base/**/*.md",
)

# 该领域用 `plugins/...` 做通用示例，不是本仓路径
EXCLUDED_PREFIXES = ("knowledge-base/claude-code-plugin-system/",)

EXCLUDED_NAMES = re.compile(r'^(CHANGELOG\.md|known-issues.*\.md)$')

# `plugins/` 前不能紧跟路径字符，否则是 `~/.claude/plugins/...` 这类别的目录
PLUGIN_PATH_RE = re.compile(r'(?<![A-Za-z0-9_.\-/])plugins/[A-Za-z0-9_<>{}*.\-/]+')

PLACEHOLDER_CHARS = frozenset("<>{}*[]$")

TRAILING_PUNCT = '.,;:。'


def iter_doc_files(repo_root):
    """产出需要检查的活跃文档。"""
    seen = set()
    for pattern in DOC_PATTERNS:
        for path in sorted(repo_root.glob(pattern)):
            if not path.is_file():
                continue
            if EXCLUDED_NAMES.match(path.name):
                continue
            rel = path.relative_to(repo_root).as_posix()
            if any(rel.startswith(prefix) for prefix in EXCLUDED_PREFIXES):
                continue
            if rel in seen:
                continue
            seen.add(rel)
            yield path


def candidate_paths(line):
    """产出一行里显式的 `plugins/...` 路径候选（已去掉尾部标点）。"""
    for match in PLUGIN_PATH_RE.finditer(line):
        yield match.group(0).rstrip(TRAILING_PUNCT)


def is_checkable(raw):
    """跳过占位符、通配与越界写法。"""
    if raw in ("plugins", "plugins/"):
        return False
    if PLACEHOLDER_CHARS & set(raw) or ".." in raw:
        return False
    return True


def check_file(path, repo_root):
    """返回该文件中指向不存在路径的问题列表。"""
    problems = []
    rel = path.relative_to(repo_root).as_posix()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        seen = set()
        for raw in candidate_paths(line):
            if not is_checkable(raw):
                continue
            target = raw.rstrip("/")
            if target in seen:
                continue
            seen.add(target)
            if not (repo_root / target).exists():
                problems.append(
                    f"{rel}:{line_no}: 引用的路径不存在：{raw}\n"
                    f"    本仓没有 {target}。文档里的 plugins/ 路径必须指向真实存在的插件或文件。")
    return problems


def check_repo(repo_root):
    repo_root = Path(repo_root)
    files = list(iter_doc_files(repo_root))
    problems = []
    for path in files:
        problems.extend(check_file(path, repo_root))
    return files, problems


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    repo_root = Path(args[0]).resolve() if args else Path(__file__).resolve().parents[1]
    files, problems = check_repo(repo_root)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        print(f"\n共 {len(problems)} 处文档引用了不存在的 plugins/ 路径（检查 {len(files)} 个文档）",
              file=sys.stderr)
        sys.exit(1)
    print(f"OK: 已检查 {len(files)} 个文档，plugins/ 路径引用全部可解析")
    sys.exit(0)


if __name__ == "__main__":
    main()
