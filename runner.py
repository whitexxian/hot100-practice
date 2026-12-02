"""Explicit local Python-script runner used by the practice application.

This deliberately runs code only when the user presses the run button. It is a
convenience runner, not a security sandbox: never execute code you do not trust.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from practice_cases import CASES, Case
from leetcode_adapter import CHILD_ADAPTER

TIMEOUT_SECONDS = 5


@dataclass(frozen=True)
class RunResult:
    stdout: str
    stderr: str
    return_code: int | None
    timed_out: bool = False

    @property
    def succeeded(self) -> bool:
        return not self.timed_out and self.return_code == 0


def run_python(source: str, stdin: str, timeout: int = TIMEOUT_SECONDS) -> RunResult:
    """Run a complete local Python script and capture its text output."""
    if getattr(sys, "frozen", False):
        return _run_frozen(source, stdin, timeout)
    try:
        completed = subprocess.run(
            [sys.executable, "-X", "utf8", "-I", "-c", source],
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        return RunResult(
            stdout=(error.stdout or "") if isinstance(error.stdout, str) else "",
            stderr=f"执行超时：程序在 {timeout} 秒内未结束。",
            return_code=None,
            timed_out=True,
        )
    except OSError as error:
        return RunResult("", f"无法启动 Python：{error}", None)
    return RunResult(completed.stdout, completed.stderr, completed.returncode)


def _run_frozen(source: str, stdin: str, timeout: int) -> RunResult:
    """Exchange files with a GUI-subsystem exe (which has no standard streams)."""
    with tempfile.TemporaryDirectory(prefix="hot100_judge_") as directory:
        request = Path(directory) / "request.json"
        response = Path(directory) / "response.json"
        request.write_text(json.dumps({"source": source, "stdin": stdin}, ensure_ascii=False), encoding="utf-8")
        try:
            completed = subprocess.run(
                [sys.executable, "--hot100-judge-worker", str(request), str(response)],
                timeout=timeout, check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired:
            return RunResult("", f"执行超时：程序在 {timeout} 秒内未结束。", None, True)
        except OSError as error:
            return RunResult("", f"无法启动判题进程：{error}", None)
        if not response.exists():
            return RunResult("", f"判题进程未返回结果（退出码 {completed.returncode}）。", completed.returncode)
        try:
            result = json.loads(response.read_text(encoding="utf-8"))
            return RunResult(result["stdout"], result["stderr"], result["return_code"])
        except (OSError, ValueError, KeyError, TypeError) as error:
            return RunResult("", f"无法读取判题结果：{error}", completed.returncode)


def normalize_output(value: str) -> str:
    """Compare output forgiving line-ending and trailing-space differences."""
    return "\n".join(line.rstrip() for line in value.replace("\r\n", "\n").replace("\r", "\n").strip().split("\n"))


def matches_expected(actual: str, expected: str) -> bool:
    return normalize_output(actual) == normalize_output(expected)


MUTATING_SLUGS = {"move-zeroes", "rotate-array", "set-matrix-zeroes", "rotate-image", "merge-sorted-array", "sort-colors", "next-permutation"}
UNORDERED_SLUGS = {"group-anagrams", "3sum", "combination-sum", "generate-parentheses", "letter-combinations-of-a-phone-number", "permutations", "subsets", "palindrome-partitioning", "n-queens", "top-k-frequent-elements"}
UNORDERED_INNER = {"group-anagrams", "3sum", "combination-sum", "subsets"}


@dataclass(frozen=True)
class JudgeCaseResult:
    passed: bool
    actual: object
    expected: object
    error: str = ""


@dataclass(frozen=True)
class JudgeResult:
    cases: tuple[JudgeCaseResult, ...]
    error: str = ""


def _canonical(value: object, slug: str) -> object:
    if slug not in UNORDERED_SLUGS or not isinstance(value, (list, tuple)):
        return value
    items = [sorted(item, key=repr) if slug in UNORDERED_INNER and isinstance(item, (list, tuple)) else item for item in value]
    return sorted(items, key=repr)


def _valid_balanced_bst(values: object, nums: list[int]) -> bool:
    if not isinstance(values, list):
        return False
    if not values:
        return not nums
    if values[0] is None:
        return False
    nodes = [{"val": values[0], "left": None, "right": None}]
    offset = 1
    for node in nodes:
        for side in ("left", "right"):
            if offset >= len(values):
                break
            value = values[offset]
            offset += 1
            if value is not None:
                child = {"val": value, "left": None, "right": None}
                node[side] = child
                nodes.append(child)
    if offset != len(values):
        return False

    def visit(node):
        if node is None:
            return [], 0, True
        left, lh, lok = visit(node["left"])
        right, rh, rok = visit(node["right"])
        return left + [node["val"]] + right, max(lh, rh) + 1, lok and rok and abs(lh - rh) <= 1

    ordering, _, balanced = visit(nodes[0])
    return balanced and ordering == nums


def official_entry_method(template: str) -> str:
    """Read the first public method in an official Python 3 class skeleton."""
    return next((match.group(1) for match in re.finditer(
        r"(?m)^    (?:async )?def ([A-Za-z_]\w*)\(", template)
        if not match.group(1).startswith("_")), "")


def judge(source: str, slug: str, timeout: int = TIMEOUT_SECONDS,
          extra_cases: tuple[Case, ...] = (), entry_method: str = "") -> JudgeResult:
    """Evaluate solve(*args) for the bundled cases in a fresh child process."""
    if slug not in CASES:
        raise ValueError("Unknown problem slug")
    if entry_method and not re.fullmatch(r"[A-Za-z_]\w*", entry_method):
        raise ValueError("Invalid method name")
    all_cases = CASES[slug] + extra_cases
    payload = json.dumps({"source": source, "args": [case.args for case in all_cases],
                          "slug": slug, "entry_method": entry_method}, ensure_ascii=False)
    script = '''import contextlib, copy, io, json, sys, traceback
payload = json.loads(sys.stdin.read())
namespace = dict(globals())
results = []
try:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(payload["source"], "<你的代码>", "exec"), namespace)
    namespace['__entry_method__'] = payload['entry_method']
    if not callable(namespace.get('solve')) and not any(
        callable(getattr(namespace.get(name), method, None))
        for name in ('Solution', 'LRUCache', 'MinStack', 'Trie', 'MedianFinder')
        if namespace.get(name) is not None
        for method in getattr(namespace[name], '__dict__', {}) if not method.startswith('_')
    ):
        raise NameError('请实现官方模板的方法，或定义 solve(*args) 函数。')
    for values in payload["args"]:
        args = copy.deepcopy(values)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                result = invoke(namespace, args, payload["slug"])
            results.append({"actual": result})
        except BaseException:
            results.append({"error": traceback.format_exc(limit=4)})
except BaseException:
    print(json.dumps({"error": traceback.format_exc(limit=4)}, ensure_ascii=False))
    sys.exit()
try:
    print(json.dumps({"cases": results}, ensure_ascii=False))
except (TypeError, ValueError) as error:
    print(json.dumps({"error": "返回值必须是 JSON 可表示的值：" + str(error)}, ensure_ascii=False))
'''
    result = run_python(CHILD_ADAPTER + "\n" + script, payload, timeout)
    if not result.succeeded:
        return JudgeResult((), result.stderr or "执行失败")
    try:
        data = json.loads(result.stdout)
        if "error" in data:
            return JudgeResult((), data["error"])
        raw = data["cases"]
        if len(raw) != len(all_cases):
            raise ValueError("用例数量不匹配")
        cases = []
        for response, case in zip(raw, all_cases):
            actual = response.get("actual")
            error = response.get("error", "")
            matches = (_valid_balanced_bst(actual, case.args[0])
                       if slug == "convert-sorted-array-to-binary-search-tree" else
                       _canonical(actual, slug) == _canonical(case.expected, slug))
            cases.append(JudgeCaseResult(not error and matches, actual, case.expected, error))
        return JudgeResult(tuple(cases))
    except (ValueError, TypeError, KeyError) as error:
        return JudgeResult((), f"判题返回格式无效：{error}")







