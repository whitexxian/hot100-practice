"""Original, locally curated JSON-style examples for every catalog entry.

The local practice contract is solve(*args) -> result, using ordinary Python
values for lists and trees. These are study tests, not proprietary hidden tests.
"""
from __future__ import annotations

from dataclasses import dataclass
from problems import PROBLEMS


@dataclass(frozen=True)
class Case:
    args: tuple
    expected: object
    note: str = "基础示例"


# Keys are slugs, so ordering changes to the catalog do not move any tests.
# Mutable arguments must be copied by the runner before each call.
_DATA: dict[str, list[Case]] = {
    "two-sum": [Case(([4, 11, 2, 7], 9), [2, 3]), Case(([5, 5], 10), [0, 1], "重复元素")],
    "group-anagrams": [Case((["eat", "tea", "tan", "ate", "nat", "bat"],), [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]])],
    "longest-consecutive-sequence": [Case(([10, 4, 20, 2, 3, 1],), 4)],
    "move-zeroes": [Case(([1, 0, 3, 0, 2],), [1, 3, 2, 0, 0])],
    "container-with-most-water": [Case(([2, 3, 4, 5, 2],), 8)],
    "3sum": [Case(([-2, 0, 2, 1, -1],), [[-2, 0, 2], [-1, 0, 1]])],
    "trapping-rain-water": [Case(([3, 0, 1, 0, 4],), 8)],
    "longest-substring-without-repeating-characters": [Case(("pwwkew",), 3)],
    "find-all-anagrams-in-a-string": [Case(("abab", "ab"), [0, 1, 2])],
    "subarray-sum-equals-k": [Case(([1, -1, 1], 1), 3)],
    "sliding-window-maximum": [Case(([2, 1, 3, 4, 0], 3), [3, 4, 4])],
    "minimum-window-substring": [Case(("ADOBECODEBANC", "ABC"), "BANC")],
    "maximum-subarray": [Case(([-3, 4, -1, 2, -5],), 5)],
    "merge-intervals": [Case(([[1, 4], [2, 5], [8, 9]],), [[1, 5], [8, 9]])],
    "rotate-array": [Case(([1, 2, 3, 4], 1), [4, 1, 2, 3])],
    "product-of-array-except-self": [Case(([1, 2, 3, 4],), [24, 12, 8, 6])],
    "first-missing-positive": [Case(([3, 4, -1, 1],), 2)],
    "set-matrix-zeroes": [Case(([[1, 0], [3, 4]],), [[0, 0], [3, 0]])],
    "spiral-matrix": [Case(([[1, 2, 3], [4, 5, 6]],), [1, 2, 3, 6, 5, 4])],
    "rotate-image": [Case(([[1, 2], [3, 4]],), [[3, 1], [4, 2]])],
    "search-a-2d-matrix-ii": [Case(([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 6), True)],
    "intersection-of-two-linked-lists": [Case(([4, 1], [5, 6], [8, 4, 5]), 8)],
    "reverse-linked-list": [Case(([1, 2, 3],), [3, 2, 1])],
    "palindrome-linked-list": [Case(([1, 2, 2, 1],), True)],
    "linked-list-cycle": [Case(([1, 2, 3], 1), True)],
    "linked-list-cycle-ii": [Case(([1, 2, 3], 1), 1)],
    "merge-two-sorted-lists": [Case(([1, 3], [2, 4]), [1, 2, 3, 4])],
    "add-two-numbers": [Case(([2, 4, 3], [5, 6, 4]), [7, 0, 8])],
    "remove-nth-node-from-end-of-list": [Case(([1, 2, 3], 2), [1, 3])],
    "swap-nodes-in-pairs": [Case(([1, 2, 3],), [2, 1, 3])],
    "reverse-nodes-in-k-group": [Case(([1, 2, 3, 4, 5], 2), [2, 1, 4, 3, 5])],
    "copy-list-with-random-pointer": [Case(([[7, None], [13, 0]],), [[7, None], [13, 0]])],
    "sort-list": [Case(([4, 1, 3, 2],), [1, 2, 3, 4])],
    "merge-k-sorted-lists": [Case(([[1, 4], [1, 3], [2, 6]],), [1, 1, 2, 3, 4, 6])],
    "lru-cache": [Case((2, [["put", 1, 9], ["put", 2, 8], ["get", 1], ["put", 3, 7], ["get", 2]]), [9, -1])],
    "binary-tree-inorder-traversal": [Case(([1, None, 2, 3],), [1, 3, 2])],
    "maximum-depth-of-binary-tree": [Case(([3, 9, 20, None, None, 15, 7],), 3)],
    "invert-binary-tree": [Case(([4, 2, 7, 1, 3, 6, 9],), [4, 7, 2, 9, 6, 3, 1])],
    "symmetric-tree": [Case(([1, 2, 2, 3, 4, 4, 3],), True)],
    "diameter-of-binary-tree": [Case(([1, 2, 3, 4, 5],), 3)],
    "binary-tree-level-order-traversal": [Case(([3, 9, 20, None, None, 15, 7],), [[3], [9, 20], [15, 7]])],
    "convert-sorted-array-to-binary-search-tree": [Case(([1, 2, 3],), [2, 1, 3])],
    "validate-binary-search-tree": [Case(([5, 1, 4, None, None, 3, 6],), False)],
    "kth-smallest-element-in-a-bst": [Case(([3, 1, 4, None, 2], 2), 2)],
    "binary-tree-right-side-view": [Case(([1, 2, 3, None, 5, None, 4],), [1, 3, 4])],
    "flatten-binary-tree-to-linked-list": [Case(([1, 2, 5, 3, 4, None, 6],), [1, 2, 3, 4, 5, 6])],
    "construct-binary-tree-from-preorder-and-inorder-traversal": [Case(([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), [3, 9, 20, None, None, 15, 7])],
    "path-sum-iii": [Case(([10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], 8), 3)],
    "lowest-common-ancestor-of-a-binary-tree": [Case(([3, 5, 1, 6, 2, 0, 8], 5, 1), 3)],
    "binary-tree-maximum-path-sum": [Case(([-10, 9, 20, None, None, 15, 7],), 42)],
    "number-of-islands": [Case((["110", "010", "001"],), 2)],
    "rotting-oranges": [Case(([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), 4)],
    "course-schedule": [Case((2, [[1, 0], [0, 1]]), False)],
    "implement-trie-prefix-tree": [Case(([["insert", "apple"], ["search", "apple"], ["search", "app"], ["startsWith", "app"]],), [True, False, True])],
    "word-search": [Case(([["A", "B"], ["C", "D"]], "ABD"), True)],
    "partition-equal-subset-sum": [Case(([1, 5, 11, 5],), True)],
    "letter-combinations-of-a-phone-number": [Case(("2",), ["a", "b", "c"])],
    "combination-sum": [Case(([2, 3, 5], 8), [[2, 2, 2, 2], [2, 3, 3], [3, 5]])],
    "generate-parentheses": [Case((1,), ["()"])],
    "word-break": [Case(("leetcode", ["leet", "code"]), True)],
    "permutations": [Case(([1, 2],), [[1, 2], [2, 1]])],
    "subsets": [Case(([1, 2],), [[], [1], [2], [1, 2]])],
    "search-insert-position": [Case(([1, 3, 5], 4), 2)],
    "search-a-2d-matrix": [Case(([[1, 3], [5, 7]], 5), True)],
    "find-first-and-last-position-of-element-in-sorted-array": [Case(([1, 2, 2, 4], 2), [1, 2])],
    "search-in-rotated-sorted-array": [Case(([4, 5, 6, 1, 2], 1), 3)],
    "find-minimum-in-rotated-sorted-array": [Case(([4, 5, 1, 2, 3],), 1)],
    "valid-parentheses": [Case(("([])",), True)],
    "min-stack": [Case(([["push", 2], ["push", 1], ["getMin"], ["pop"], ["top"]],), [1, 2])],
    "decode-string": [Case(("2[a3[b]]",), "abbbabbb")],
    "daily-temperatures": [Case(([30, 40, 35, 50],), [1, 2, 1, 0])],
    "largest-rectangle-in-histogram": [Case(([2, 1, 5, 6, 2, 3],), 10)],
    "climbing-stairs": [Case((4,), 5)],
    "pascals-triangle": [Case((3,), [[1], [1, 1], [1, 2, 1]])],
    "house-robber": [Case(([2, 7, 9, 3, 1],), 12)],
    "perfect-squares": [Case((12,), 3)],
    "coin-change": [Case(([1, 2, 5], 11), 3)],
    "word-break-ii": [Case(("catsanddog", ["cat", "cats", "and", "sand", "dog"]), ["cats and dog", "cat sand dog"])],
    "longest-increasing-subsequence": [Case(([10, 9, 2, 5, 3, 7, 101, 18],), 4)],
    "maximum-product-subarray": [Case(([2, 3, -2, 4],), 6)],
    "palindrome-partitioning": [Case(("aab",), [["a", "a", "b"], ["aa", "b"]])],
    "longest-valid-parentheses": [Case((")()())",), 4)],
    "unique-paths": [Case((3, 2), 3)],
    "minimum-path-sum": [Case(([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), 7)],
    "longest-palindromic-substring": [Case(("cbbd",), "bb")],
    "longest-common-subsequence": [Case(("abcde", "ace"), 3)],
    "edit-distance": [Case(("horse", "ros"), 3)],
    "best-time-to-buy-and-sell-stock": [Case(([7, 1, 5, 3, 6, 4],), 5)],
    "best-time-to-buy-and-sell-stock-ii": [Case(([7, 1, 5, 3, 6, 4],), 7)],
    "best-time-to-buy-and-sell-stock-iii": [Case(([3, 3, 5, 0, 0, 3, 1, 4],), 6)],
    "jump-game": [Case(([2, 3, 1, 1, 4],), True)],
    "jump-game-ii": [Case(([2, 3, 1, 1, 4],), 2)],
    "merge-sorted-array": [Case(([1, 2, 3, 0, 0], 3, [2, 5], 2), [1, 2, 2, 3, 5])],
    "sort-colors": [Case(([2, 0, 1, 2, 1],), [0, 1, 1, 2, 2])],
    "next-permutation": [Case(([1, 2, 3],), [1, 3, 2])],
    "find-the-duplicate-number": [Case(([1, 3, 4, 2, 2],), 2)],
    "missing-number": [Case(([3, 0, 1],), 2)],
    "single-number": [Case(([4, 1, 2, 1, 2],), 4)],
    "partition-labels": [Case(("ababcbacadefegdehijhklij",), [9, 7, 8])],
    "meeting-rooms-ii": [Case(([[0, 30], [5, 10], [15, 20]],), 2)],
}

_EXTRA: dict[str, Case] = {
    "longest-consecutive-sequence": Case(([8, 8, 8],), 1, "重复数字"),
    "move-zeroes": Case(([0, 0, 0],), [0, 0, 0], "全部为零"),
    "container-with-most-water": Case(([1, 1],), 1, "最少两根柱子"),
    "3sum": Case(([0, 0, 0, 0],), [[0, 0, 0]], "结果去重"),
    "trapping-rain-water": Case(([1, 2, 3],), 0, "无法积水"),
    "longest-substring-without-repeating-characters": Case(("",), 0, "空字符串"),
    "subarray-sum-equals-k": Case(([1, 2, 3], 3), 2, "不同起点"),
    "maximum-subarray": Case(([-3, -2, -5],), -2, "全部负数"),
    "rotate-array": Case(([1, 2, 3], 4), [3, 1, 2], "步数超过长度"),
    "first-missing-positive": Case(([1, 2, 3],), 4, "前缀完整"),
    "search-a-2d-matrix-ii": Case(([[1, 3], [2, 4]], 5), False, "目标不存在"),
    "reverse-linked-list": Case(([],), [], "空链表"),
    "linked-list-cycle": Case(([1, 2, 3], -1), False, "无环"),
    "linked-list-cycle-ii": Case(([1, 2, 3], -1), -1, "无环"),
    "minimum-window-substring": Case(("abc", "z"), "", "无满足的子串"),
    "symmetric-tree": Case(([1, 2, 2, None, 3, None, 3],), False, "节点位置不对称"),
    "course-schedule": Case((2, [[1, 0]]), True, "没有依赖环"),
    "word-break": Case(("catsandog", ["cats", "dog", "sand", "and", "cat"]), False, "不可完整拆分"),
    "search-insert-position": Case(([1, 3, 5], 0), 0, "插在最前"),
    "valid-parentheses": Case(("([)]",), False, "交叉匹配无效"),
    "coin-change": Case(([2], 3), -1, "无法凑出"),
    "best-time-to-buy-and-sell-stock": Case(([5, 4, 3],), 0, "无法盈利"),
    "jump-game": Case(([3, 2, 1, 0, 4],), False, "无法到达末尾"),
    "missing-number": Case(([0],), 1, "缺少最后一个"),
}
for _slug, _case in _EXTRA.items():
    _DATA[_slug].append(_case)

for _old in ("word-break-ii", "best-time-to-buy-and-sell-stock-ii",
             "best-time-to-buy-and-sell-stock-iii", "merge-sorted-array",
             "missing-number", "meeting-rooms-ii"):
    _DATA.pop(_old)

_DATA.update({
    "n-queens": [Case((4,), [[".Q..", "...Q", "Q...", "..Q."],
                             ["..Q.", "Q...", "...Q", ".Q.."]])],
    "top-k-frequent-elements": [Case(([1, 1, 1, 2, 2, 3], 2), [1, 2])],
    "find-median-from-data-stream": [Case(([["addNum", 1], ["addNum", 2],
                                            ["findMedian"], ["addNum", 3], ["findMedian"]],), [1.5, 2.0])],
    "kth-largest-element-in-an-array": [Case(([3, 2, 1, 5, 6, 4], 2), 5)],
    "majority-element": [Case(([2, 2, 1, 1, 1, 2, 2],), 2)],
    "median-of-two-sorted-arrays": [Case(([1, 3], [2]), 2.0),
                                    Case(([1, 2], [3, 4]), 2.5, "偶数个元素")],
})

CASES: dict[str, tuple[Case, ...]] = {key: tuple(value) for key, value in _DATA.items()}
assert set(CASES) == {problem.slug for problem in PROBLEMS}, "Each problem needs curated test cases"




