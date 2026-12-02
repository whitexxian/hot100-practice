"""Tests for the isolated Hot 100 practice application data and storage."""
from __future__ import annotations

import tempfile
import unittest
import json
from contextlib import redirect_stdout
from datetime import date, timedelta
from email.message import Message
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch

from achievements import DIFFICULTY_NUMBERS, TROPHIES, record_ac, record_event, streaks
from cache_assets import cache_images
from daily_plan import choose_today, progress_today
from full_statements import STATEMENTS
from hints import CONCEPTS, PYTHON_EXAMPLES, hint_for
from judge_worker import run_worker
from official_content import cases_for, load_content, parse_content
from practice_cases import CASES
from problems import PROBLEMS
from runner import judge, matches_expected, official_entry_method, run_python
from storage import ProgressStore
from study_guide import _EXPLANATIONS, _GUIDANCE, description
from sync_official import fetch_question, sync


class ProblemDataTests(unittest.TestCase):
    def test_catalog_contains_100_unique_local_problems(self) -> None:
        self.assertEqual(len(PROBLEMS), 100)
        self.assertEqual(len({problem.number for problem in PROBLEMS}), 100)
        self.assertEqual(len({problem.slug for problem in PROBLEMS}), 100)
        self.assertEqual(PROBLEMS[0].number, 1)
        self.assertEqual(PROBLEMS[-1].number, 100)

    def test_problem_metadata_is_complete(self) -> None:
        for problem in PROBLEMS:
            with self.subTest(number=problem.number):
                self.assertTrue(problem.title)
                self.assertTrue(problem.summary)
                self.assertTrue(problem.tags)
                self.assertTrue(problem.url.startswith("https://leetcode.cn/problems/"))

    def test_every_problem_has_local_examples_and_uncorrupted_guidance(self) -> None:
        self.assertEqual(set(CASES), {problem.slug for problem in PROBLEMS})
        self.assertEqual(set(_GUIDANCE), set(CASES))
        self.assertEqual(set(STATEMENTS), set(CASES))
        self.assertEqual(set(_EXPLANATIONS), set(CASES))
        for problem in PROBLEMS:
            with self.subTest(slug=problem.slug):
                text = description(problem)
                self.assertGreater(len(STATEMENTS[problem.slug]), 35)
                self.assertIn("题目描述\n" + STATEMENTS[problem.slug], text)
                self.assertIn("示例 1", text)
                self.assertIn("期望返回", text)
                self.assertIn("解释：", text)
                self.assertIn("本地判题接口", text)
                self.assertLess(text.index("题目描述"), text.index("本地判题接口"))
                self.assertNotIn("\ufffd", repr(problem) + text)
                self.assertTrue(CASES[problem.slug])
                for case in CASES[problem.slug]:
                    json.dumps([case.args, case.expected])

    def test_node_identity_is_not_misrepresented_as_local_value_equality(self) -> None:
        text = description(PROBLEMS[21])
        self.assertIn("节点身份", text.split("本地判题接口")[0])
        self.assertIn("不检查真实节点身份", text.split("本地判题接口")[1])

    def test_corrected_title_and_difficulty(self) -> None:
        self.assertEqual(PROBLEMS[46].title, "从前序与中序遍历序列构造二叉树")
        self.assertEqual(PROBLEMS[1].difficulty, "中等")

    def test_beginner_hints_cover_every_problem(self) -> None:
        self.assertEqual(set(PYTHON_EXAMPLES), set(CONCEPTS))
        for tag, example in PYTHON_EXAMPLES.items():
            with self.subTest(tag=tag), redirect_stdout(StringIO()):
                exec(compile(example, f"<hint:{tag}>", "exec"), {})
        for problem in PROBLEMS:
            with self.subTest(slug=problem.slug):
                text = hint_for(problem)
                self.assertIn("数据结构", text)
                self.assertIn("Python 示例：", text)
                for tag in [tag for tag in problem.tags if tag in CONCEPTS][:3]:
                    self.assertIn(PYTHON_EXAMPLES[tag], text)
                self.assertIn("思考方向", text)
                self.assertNotIn("\ufffd", text)

    def test_official_template_cache_has_100_python_snippets(self) -> None:
        imported = load_content()
        self.assertEqual(len(imported), 100)
        self.assertTrue(all(question.template for question in imported.values()))


class ProgressStoreTests(unittest.TestCase):
    def test_changes_persist_and_toggle(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            store = ProgressStore(path)
            self.assertFalse(store.completed(1))
            self.assertTrue(store.toggle_completed(1))
            self.assertTrue(store.toggle_starred(1))
            store.set_text("notes", 1, "哈希表")
            store.set_text("code", 1, "print('ok')")
            store.set_text("stdin", 1, "3\n")
            store.set_text("expected", 1, "6")
            self.assertEqual(store.toggle_theme(), "dark")
            store.save()
            reloaded = ProgressStore(path)
            self.assertTrue(reloaded.completed(1))
            self.assertTrue(reloaded.starred(1))
            self.assertEqual(reloaded.text("notes", 1), "哈希表")
            self.assertEqual(reloaded.text("stdin", 1), "3\n")
            self.assertEqual(reloaded.theme(), "dark")
            self.assertFalse(reloaded.toggle_completed(1))

    def test_malformed_file_uses_safe_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text("not json", encoding="utf-8")
            store = ProgressStore(path)
            self.assertEqual(store.state["completed"], [])
            self.assertEqual(store.text("code", 5), "")

    def test_unknown_text_section_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = ProgressStore(Path(directory) / "progress.json")
            with self.assertRaises(ValueError):
                store.set_text("unknown", 1, "value")

    def test_old_catalog_progress_is_backed_up_and_detached(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            legacy = {"completed": [1, 78, 100], "starred": [78],
                      "code": {"1": "first", "78": "old work"},
                      "notes": {"100": "legacy note"}, "theme": "dark"}
            path.write_text(json.dumps(legacy, ensure_ascii=False), encoding="utf-8")
            store = ProgressStore(path)
            self.assertEqual(store.state["completed"], [1])
            self.assertEqual(store.text("code", 1), "first")
            self.assertEqual(store.text("code", 78), "")
            self.assertEqual(store.theme(), "dark")
            self.assertEqual(store.state["catalog_version"], 2)
            backup = path.with_name(path.name + ".before_hot100_fix.bak")
            self.assertEqual(json.loads(backup.read_text(encoding="utf-8")), legacy)
            store.save()
            self.assertEqual(ProgressStore(path).state["completed"], [1])

    def test_daily_configuration_and_existing_code_survive_reload(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            store = ProgressStore(path)
            store.state.update(daily_goal=4, plan_category="数组", plan_difficulty="中等",
                               plan_date="2026-09-28", plan_numbers=[1, 3], plan_pinned=[8])
            store.set_text("code", 1, "def solve(): return 42")
            store.save()
            restored = ProgressStore(path)
            self.assertEqual(restored.state["daily_goal"], 4)
            self.assertEqual(restored.state["plan_numbers"], [1, 3])
            self.assertEqual(restored.text("code", 1), "def solve(): return 42")

    def test_new_and_legacy_daily_plan_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            self.assertFalse(ProgressStore(path).state["plan_enabled"])
            path.write_text(json.dumps({"catalog_version": 2, "plan_date": "2026-09-27",
                                        "plan_numbers": [1], "achievements": ["ac3", "ac50", "ac1"]}), encoding="utf-8")
            state = ProgressStore(path).state
            self.assertTrue(state["plan_enabled"])
            self.assertEqual(state["plan_numbers"], [1])
            self.assertEqual(state["achievements"], ["ac50", "ac1"])
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["achievements"],
                             ["ac3", "ac50", "ac1"])  # Loading never rewrites user files.

    def test_invalid_achievement_progress_is_sanitized(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text(json.dumps({
                "catalog_version": 2,
                "ac_numbers": [1, 1, 0, 101, True, "2"],
                "ac_dates": {"1": "2026-09-28", "101": "2026-09-28", "2": "bad-day"},
                "ac_days": ["2026-09-28", "2026-09-28", "2026-02-31"],
                "achievements": ["ac1", "ac1", "imaginary", 10],
            }), encoding="utf-8")
            state = ProgressStore(path).state
            self.assertEqual(state["ac_numbers"], [1])
            self.assertEqual(state["ac_dates"], {"1": "2026-09-28"})
            self.assertEqual(state["ac_days"], ["2026-09-28"])
            self.assertEqual(state["achievements"], ["ac1"])


class DailyPlanTests(unittest.TestCase):
    def test_fixed_day_goal_preferences_pins_and_completed(self) -> None:
        day = date(2026, 9, 28)
        filtered = choose_today(PROBLEMS, {1}, day=day, goal=4,
                                category="数组", difficulty="中等", pinned=(3, 3, 1))
        self.assertEqual(filtered, choose_today(PROBLEMS, {1}, day=day, goal=4,
                                               category="数组", difficulty="中等", pinned=(3, 3, 1)))
        self.assertEqual(filtered[0], 3)
        self.assertEqual(len(filtered), len(set(filtered)))
        self.assertNotIn(1, filtered)
        self.assertTrue(all("数组" in PROBLEMS[n-1].tags and PROBLEMS[n-1].difficulty == "中等" for n in filtered))
        self.assertEqual(progress_today({str(filtered[0]): day.isoformat()}, filtered, day), 1)
        self.assertEqual(progress_today({str(filtered[0]): day.isoformat()}, filtered, date(2026, 9, 29)), 0)


class AchievementTests(unittest.TestCase):
    def test_trophy_catalog_has_ps_style_tier_limits(self) -> None:
        self.assertEqual(len(TROPHIES), 24)
        self.assertEqual(len({cup.key for cup in TROPHIES}), len(TROPHIES))
        self.assertEqual({tier: sum(cup.tier == tier for cup in TROPHIES) for tier in
                          ("铜奖杯", "银奖杯", "金奖杯", "白金奖杯")},
                         {"铜奖杯": 12, "银奖杯": 6, "金奖杯": 5, "白金奖杯": 1})
        keys = {cup.key for cup in TROPHIES}
        self.assertFalse(keys & {"ac3", "ac10", "ac15", "streak2", "streak3",
                                 "ac25", "ac35", "ac60", "streak100"})
        self.assertEqual(next(cup.tier for cup in TROPHIES if cup.key == "ac50"), "银奖杯")

    def test_first_use_events_are_explicit_and_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state = ProgressStore(Path(directory) / "state.json").state
            self.assertEqual(state["achievements"], [])
            for key in ("plan_first", "hint_first", "note_first"):
                self.assertEqual([cup.key for cup in record_event(state, key)], [key])
                self.assertEqual(record_event(state, key), [])
            with self.assertRaises(ValueError):
                record_event(state, "fake")
            self.assertEqual(state["ac_numbers"], [])

    def test_difficulty_trophies_need_distinct_catalog_ac(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state = ProgressStore(Path(directory) / "state.json").state
            day = date(2026, 9, 28)
            easy = sorted(DIFFICULTY_NUMBERS["简单"])
            medium = sorted(DIFFICULTY_NUMBERS["中等"])
            hard = sorted(DIFFICULTY_NUMBERS["困难"])
            self.assertTrue(easy and medium and hard)
            for level, numbers, first, all_key in (("简单", easy, "easy_first", "easy_all"),
                                                    ("中等", medium, "medium_first", "medium_all"),
                                                    ("困难", hard, "hard_first", "hard_all")):
                with self.subTest(level=level):
                    record_ac(state, numbers[0], day)
                    self.assertIn(first, state["achievements"])
                    if len(numbers) > 1:
                        self.assertNotIn(all_key, state["achievements"])
                    for _ in range(3):
                        record_ac(state, numbers[0], day)
                    self.assertNotIn(all_key, state["achievements"])
                    for number in numbers[1:]:
                        record_ac(state, number, day)
                    self.assertIn(all_key, state["achievements"])

    def test_first_ak_requires_every_planned_problem_to_ac_on_same_day(self) -> None:
        day = date(2026, 9, 28)
        with tempfile.TemporaryDirectory() as directory:
            state = ProgressStore(Path(directory) / "state.json").state
            state["plan_date"] = day.isoformat()
            state["plan_numbers"] = [1, 2]
            first = record_ac(state, 1, day)
            self.assertIn("ac1", [cup.key for cup in first])
            self.assertNotIn("first_ak", state["achievements"])
            second = record_ac(state, 2, day)
            self.assertIn("first_ak", [cup.key for cup in second])
            self.assertEqual(record_ac(state, 2, day), [])
            self.assertEqual(state["ac_numbers"], [1, 2])
            self.assertEqual(len(state["ac_days"]), 1)
            self.assertIn("double_day", state["achievements"])
            self.assertNotIn("daily5", state["achievements"])

    def test_all_tiers_and_streaks_persist_across_year_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            state = ProgressStore(path).state
            start = date(2025, 12, 24)
            unlocked = set()
            for offset in range(100):
                unlocked.update(cup.key for cup in record_ac(state, offset + 1, start + timedelta(days=offset)))
            self.assertEqual(unlocked, {cup.key for cup in TROPHIES} -
                             {"first_ak", "double_day", "daily5", "repeat_day", "ac100",
                              "plan_first", "hint_first", "note_first"})
            self.assertNotIn("ac100", state["achievements"])
            self.assertEqual(streaks(state["ac_days"], start + timedelta(days=99)), (100, 100))
            self.assertEqual(streaks(state["ac_days"], start + timedelta(days=101)), (0, 100))
            extra_day = start + timedelta(days=100)
            state["plan_date"] = extra_day.isoformat()
            state["plan_numbers"] = [1, 2, 3, 4, 5]
            for key in ("plan_first", "hint_first", "note_first"):
                self.assertNotIn("ac100", [cup.key for cup in record_event(state, key)])
            for number in range(1, 5):
                self.assertNotIn("ac100", [cup.key for cup in record_ac(state, number, extra_day)])
            self.assertIn("ac100", [cup.key for cup in record_ac(state, 5, extra_day)])
            self.assertEqual(set(state["achievements"]), {cup.key for cup in TROPHIES})
            store = ProgressStore(path)
            store.state = state
            store.save()
            restored = ProgressStore(path)
            self.assertEqual(len(restored.state["ac_numbers"]), 100)
            self.assertIn("ac100", restored.state["achievements"])
            self.assertIn("hard_all", restored.state["achievements"])

    def test_weekend_repeat_and_distinct_daily_ac_rules(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state = ProgressStore(Path(directory) / "state.json").state
            saturday = date(2026, 10, 3)
            self.assertIn("weekend", [cup.key for cup in record_ac(state, 1, saturday)])
            self.assertNotIn("double_day", state["achievements"])
            self.assertEqual(record_ac(state, 1, saturday), [])
            self.assertNotIn("double_day", state["achievements"])
            sunday = saturday + timedelta(days=1)
            self.assertIn("repeat_day", [cup.key for cup in record_ac(state, 1, sunday)])
            self.assertNotIn("double_day", state["achievements"])
            record_ac(state, 2, sunday)
            self.assertIn("double_day", state["achievements"])
            for number in (3, 4, 5):
                record_ac(state, number, sunday)
            self.assertIn("daily5", state["achievements"])

    def test_duplicate_problems_do_not_increase_unique_ac_count(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state = ProgressStore(Path(directory) / "state.json").state
            today = date(2026, 9, 28)
            record_ac(state, 1, today)
            record_ac(state, 1, today + timedelta(days=1))
            self.assertEqual(state["ac_numbers"], [1])
            self.assertEqual(streaks(state["ac_days"], today + timedelta(days=1)), (2, 2))
            with self.assertRaises(ValueError):
                record_ac(state, 0, today)


class LocalRunnerTests(unittest.TestCase):
    def test_frozen_worker_protocol(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "request.json"
            response = Path(directory) / "response.json"
            request.write_text(json.dumps({"source": "print(int(input()) * 2)", "stdin": "21\n"}), encoding="utf-8")
            run_worker(str(request), str(response))
            self.assertEqual(json.loads(response.read_text(encoding="utf-8")),
                             {"stdout": "42\n", "stderr": "", "return_code": 0})
            request.write_text(json.dumps({"source": "raise RuntimeError('bad')", "stdin": ""}), encoding="utf-8")
            run_worker(str(request), str(response))
            result = json.loads(response.read_text(encoding="utf-8"))
            self.assertEqual(result["return_code"], 1)
            self.assertIn("RuntimeError: bad", result["stderr"])

    def test_runs_python_with_standard_input(self) -> None:
        result = run_python("number = int(input())\nprint(number * 2)", "21\n")
        self.assertTrue(result.succeeded)
        self.assertEqual(result.stdout, "42\n")
        self.assertTrue(matches_expected(result.stdout, "42\n"))

    def test_detects_different_output(self) -> None:
        self.assertFalse(matches_expected("one\n", "two\n"))

    def test_stops_infinite_loop(self) -> None:
        result = run_python("while True: pass", "", timeout=1)
        self.assertTrue(result.timed_out)
        self.assertIn("超时", result.stderr)

    def test_judge_runs_all_cases_and_detects_failure(self) -> None:
        solution = "def solve(nums, target):\n    return [2, 3]"
        result = judge(solution, "two-sum")
        self.assertEqual([case.passed for case in result.cases], [True, False])

    def test_container_with_most_water_accepts_correct_max_area(self) -> None:
        slug = "container-with-most-water"
        self.assertEqual(CASES[slug][0].args, ([2, 3, 4, 5, 2],))
        self.assertEqual(CASES[slug][0].expected, 8)
        result = judge("def solve(height):\n    left, right = 0, len(height) - 1\n    best = 0\n    while left < right:\n        best = max(best, min(height[left], height[right]) * (right - left))\n        if height[left] < height[right]:\n            left += 1\n        else:\n            right -= 1\n    return best", slug)
        self.assertFalse(result.error, result.error)
        self.assertTrue(all(case.passed for case in result.cases), result.cases)
        self.assertIn("期望返回：8", description(next(problem for problem in PROBLEMS if problem.slug == slug)))

    def test_judge_accepts_in_place_and_unordered_results(self) -> None:
        mutated = judge("def solve(nums):\n    nums.sort()", "sort-colors")
        self.assertTrue(mutated.cases[0].passed)
        reordered = judge("def solve(nums):\n    return [[\"bat\"], [\"nat\", \"tan\"], [\"tea\", \"ate\", \"eat\"]]", "group-anagrams")
        self.assertFalse(reordered.error, reordered.error)
        self.assertTrue(reordered.cases[0].passed)

    def test_judge_explains_missing_solve_and_errors(self) -> None:
        self.assertIn("solve", judge("class Solution: pass", "two-sum").error)
        result = judge("def solve(nums, target):\n    raise RuntimeError('oops')", "two-sum")
        self.assertFalse(result.cases[0].passed)
        self.assertIn("oops", result.cases[0].error)

    def test_judge_times_out_and_rejects_unknown_problems(self) -> None:
        self.assertIn("超时", judge("def solve(*args):\n    while True: pass", "two-sum", timeout=1).error)
        with self.assertRaises(ValueError):
            judge("", "not-in-catalog")

    def test_replacement_problems_have_working_judge_cases(self) -> None:
        implementations = {
            "n-queens": "def solve(n):\n    return [['..Q.', 'Q...', '...Q', '.Q..'], ['.Q..', '...Q', 'Q...', '..Q.']]",
            "top-k-frequent-elements": "def solve(nums, k):\n    return [2, 1]",
            "find-median-from-data-stream": "def solve(ops):\n    a=[]; result=[]\n    for op in ops:\n        if op[0]=='addNum': a.append(op[1])\n        else:\n            b=sorted(a); m=len(b)\n            result.append((b[(m-1)//2]+b[m//2])/2)\n    return result",
            "kth-largest-element-in-an-array": "def solve(nums, k):\n    return sorted(nums, reverse=True)[k-1]",
            "majority-element": "def solve(nums):\n    return max(set(nums),key=nums.count)",
            "median-of-two-sorted-arrays": "def solve(a, b):\n    nums=sorted(a+b); n=len(nums)\n    return (nums[(n-1)//2]+nums[n//2])/2",
        }
        for slug, code in implementations.items():
            with self.subTest(slug=slug):
                result = judge(code, slug)
                self.assertFalse(result.error, result.error)
                self.assertTrue(all(case.passed for case in result.cases), result.cases)

    def test_official_class_templates_support_arrays_links_trees_and_design(self) -> None:
        solutions = {
            "two-sum": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        for i in range(len(nums)):\n            for j in range(i+1,len(nums)):\n                if nums[i]+nums[j]==target: return [i,j]",
            "reverse-linked-list": "class Solution:\n    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        prev=None\n        while head:\n            head.next,prev,head=prev,head,head.next\n        return prev",
            "binary-tree-inorder-traversal": "class Solution:\n    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:\n        return self.inorderTraversal(root.left)+[root.val]+self.inorderTraversal(root.right) if root else []",
            "find-median-from-data-stream": "class MedianFinder:\n    def __init__(self): self.a=[]\n    def addNum(self,num): self.a.append(num)\n    def findMedian(self):\n        a=sorted(self.a); n=len(a)\n        return (a[(n-1)//2]+a[n//2])/2",
        }
        for slug, source in solutions.items():
            with self.subTest(slug=slug):
                result = judge(source, slug)
                self.assertFalse(result.error, result.error)
                self.assertTrue(all(case.passed for case in result.cases), result.cases)

    def test_official_node_reference_problems_and_template_method(self) -> None:
        self.assertEqual(official_entry_method(load_content()["copy-list-with-random-pointer"].template), "copyRandomList")
        sources = {
            "intersection-of-two-linked-lists": "class Solution:\n    def getIntersectionNode(self,a,b):\n        seen=set()\n        while a:\n            seen.add(a);a=a.next\n        while b:\n            if b in seen:return b\n            b=b.next",
            "lowest-common-ancestor-of-a-binary-tree": "class Solution:\n    def lowestCommonAncestor(self,root,p,q):\n        if not root or root is p or root is q:return root\n        a=self.lowestCommonAncestor(root.left,p,q)\n        b=self.lowestCommonAncestor(root.right,p,q)\n        return root if a and b else a or b",
            "copy-list-with-random-pointer": "class Solution:\n    def copyRandomList(self,head:'Optional[Node]')->'Optional[Node]':\n        if not head:return None\n        nodes={}\n        cur=head\n        while cur:\n            nodes[cur]=Node(cur.val);cur=cur.next\n        for old,new in nodes.items():\n            new.next=nodes.get(old.next);new.random=nodes.get(old.random)\n        return nodes[head]",
        }
        for slug, source in sources.items():
            with self.subTest(slug=slug):
                result = judge(source, slug, entry_method=official_entry_method(load_content()[slug].template))
                self.assertFalse(result.error, result.error)
                self.assertTrue(all(case.passed for case in result.cases), result.cases)

    def test_sorted_array_accepts_multiple_balanced_bst_shapes(self) -> None:
        solution = ("class Solution:\n"
                    "    def sortedArrayToBST(self, nums):\n"
                    "        if not nums:return None\n"
                    "        mid=(len(nums)-1)//2\n"
                    "        root=TreeNode(nums[mid])\n"
                    "        root.left=self.sortedArrayToBST(nums[:mid])\n"
                    "        root.right=self.sortedArrayToBST(nums[mid+1:])\n"
                    "        return root")
        result = judge(solution, "convert-sorted-array-to-binary-search-tree")
        self.assertFalse(result.error, result.error)
        self.assertTrue(result.cases[0].passed, result.cases)


class LicensedContentTests(unittest.TestCase):
    def test_imported_html_and_cases_do_not_replace_local_cases(self) -> None:
        document = {"problems": {"two-sum": {
            "html": "<p>已获授权的题目</p>",
            "cases": [{"args": [[3, 4], 7], "expected": [0, 1]}],
        }}}
        imported = parse_content(document)
        self.assertEqual(imported["two-sum"].html, "<p>已获授权的题目</p>")
        self.assertEqual(len(cases_for("two-sum", imported)), len(CASES["two-sum"]) + 1)
        solution = "def solve(nums, target):\n    return [0,1]"
        result = judge(solution, "two-sum", extra_cases=imported["two-sum"].cases)
        self.assertEqual(len(result.cases), 3)
        self.assertTrue(result.cases[-1].passed)

    def test_import_rejects_unknown_problem_or_bad_cases(self) -> None:
        for data in ({"problems": {"bad-slug": {"html": "text"}}},
                     {"problems": {"two-sum": {"html": "text", "cases": [{"args": [1]}]}}}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse_content(data)

    def test_import_is_utf8_and_does_not_touch_progress(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "content.json"
            data = {"problems": {"two-sum": {"html": "<p>你好，题干</p>"}}}
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.assertIn("你好", load_content(path)["two-sum"].html)
            self.assertEqual(load_content(Path(directory) / "absent.json"), {})

    def test_cached_substitute_content_is_archived_before_migration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "official.json"
            old = {"problems": {"meeting-rooms-ii": {"html": "<p>old</p>"},
                                "two-sum": {"html": "<p>kept</p>"}}}
            path.write_text(json.dumps(old), encoding="utf-8")
            current = load_content(path)
            self.assertEqual(set(current), {"two-sum"})
            backup = path.with_name(path.name + ".before_hot100_fix.bak")
            self.assertEqual(json.loads(backup.read_text(encoding="utf-8")), old)

    def test_sync_keeps_existing_authorized_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "content.json"
            path.write_text(json.dumps({"problems": {"two-sum": {
                "html": "<p>旧版</p>", "cases": [{"args": [[3, 4], 7], "expected": [0, 1]}]}}},
                ensure_ascii=False), encoding="utf-8")
            with patch("sync_official.fetch_question", return_value=("<p>新版</p>", "示例", "class Solution: pass")) as mocked:
                count, failures = sync(["two-sum"], path, force=True)
            self.assertEqual((count, failures), (1, []))
            mocked.assert_called_once_with("two-sum")
            imported = load_content(path)["two-sum"]
            self.assertEqual(imported.html, "<p>新版</p>")
            self.assertEqual(imported.cases[0].args, ([3, 4], 7))
            self.assertEqual(imported.template, "class Solution: pass")

    def test_fetch_reads_official_chinese_content(self) -> None:
        response = BytesIO(json.dumps({"data": {"question": {
            "translatedContent": "<p>已授权中文题干</p>", "exampleTestcases": "[1,2]"}}},
            ensure_ascii=False).encode("utf-8"))
        with patch("sync_official.urlopen", return_value=response):
            self.assertEqual(fetch_question("two-sum"), ("<p>已授权中文题干</p>", "[1,2]", ""))

    def test_images_become_local_references(self) -> None:
        class Response(BytesIO):
            def __init__(self) -> None:
                super().__init__(b"image bytes")
                self.headers = Message()
                self.headers.add_header("Content-Type", "image/png")

        with tempfile.TemporaryDirectory() as directory:
            with patch("cache_assets.urlopen", return_value=Response()):
                html, count, failures = cache_images('<img src="https://example.org/a.png">',
                                                    "two-sum", Path(directory) / "official_assets")
            self.assertEqual((count, failures), (1, []))
            self.assertIn("official_assets/two-sum/", html)
            self.assertEqual(len(list(Path(directory).rglob("*.png"))), 1)


if __name__ == "__main__":
    unittest.main()















