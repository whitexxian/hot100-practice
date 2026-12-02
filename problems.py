"""Local metadata for a 100-problem interview-practice curriculum.

Descriptions are original study summaries rather than copied problem statements.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class Problem:
    number: int
    title: str
    title_en: str
    difficulty: str
    tags: tuple[str, ...]
    summary: str
    starter_code: str
    slug: str

    @property
    def url(self) -> str:
        return f"https://leetcode.cn/problems/{self.slug}/"


def _template(name: str) -> str:
    return f'''# {name}\n# 按题目示例参数顺序接收输入，返回结果。\ndef solve(*args):\n    raise NotImplementedError("请实现解题函数")\n'''


def _make(number: int, title: str, title_en: str, difficulty: str, tags: str, summary: str, slug: str) -> Problem:
    return Problem(number, title, title_en, difficulty, tuple(tags.split("/")), summary, _template(title_en), slug)


_RAW: Final[tuple[tuple[str, str, str, str, str, str], ...]] = (
    ("两数之和", "Two Sum", "简单", "数组/哈希", "在数组中找出两个元素，使它们的和等于目标值，并返回它们的位置。", "two-sum"),
    ("字母异位词分组", "Group Anagrams", "中等", "数组/哈希/字符串", "将由相同字母构成、排列顺序不同的字符串归入同一组。", "group-anagrams"),
    ("最长连续序列", "Longest Consecutive Sequence", "中等", "数组/哈希", "找出无序整数数组中数值连续的一段的最大长度。", "longest-consecutive-sequence"),
    ("移动零", "Move Zeroes", "简单", "数组/双指针", "原地把所有零移动到数组末尾，同时保持非零元素相对顺序。", "move-zeroes"),
    ("盛最多水的容器", "Container With Most Water", "中等", "数组/双指针", "选择两条竖线和横轴组成容器，求可容纳水量的最大值。", "container-with-most-water"),
    ("三数之和", "3Sum", "中等", "数组/双指针/排序", "找出所有三个数之和为零且不重复的三元组。", "3sum"),
    ("接雨水", "Trapping Rain Water", "困难", "数组/双指针/栈", "给定柱高，计算降雨后各柱之间能积存的总水量。", "trapping-rain-water"),
    ("无重复字符的最长子串", "Longest Substring Without Repeating Characters", "中等", "哈希/滑动窗口/字符串", "求不包含重复字符的连续子串的最大长度。", "longest-substring-without-repeating-characters"),
    ("找到字符串中所有字母异位词", "Find All Anagrams in a String", "中等", "哈希/滑动窗口/字符串", "找出文本中所有与模式串字母组成相同的子串起点。", "find-all-anagrams-in-a-string"),
    ("和为 K 的子数组", "Subarray Sum Equals K", "中等", "数组/哈希/前缀和", "统计连续子数组中元素和恰好为给定值的数量。", "subarray-sum-equals-k"),
    ("滑动窗口最大值", "Sliding Window Maximum", "困难", "队列/滑动窗口", "对每个固定长度窗口，输出其中的最大值。", "sliding-window-maximum"),
    ("最小覆盖子串", "Minimum Window Substring", "困难", "哈希/滑动窗口/字符串", "找出源字符串中包含目标字符串全部所需字符的最短片段。", "minimum-window-substring"),
    ("最大子数组和", "Maximum Subarray", "中等", "数组/动态规划", "求连续子数组的最大元素和。", "maximum-subarray"),
    ("合并区间", "Merge Intervals", "中等", "数组/排序", "合并彼此重叠的区间，得到不相交的结果。", "merge-intervals"),
    ("轮转数组", "Rotate Array", "中等", "数组/数学", "将数组元素向右循环移动指定步数。", "rotate-array"),
    ("除自身以外数组的乘积", "Product of Array Except Self", "中等", "数组/前缀和", "构造每个位置除自身外其他元素的乘积，且不使用除法。", "product-of-array-except-self"),
    ("缺失的第一个正数", "First Missing Positive", "困难", "数组/原地哈希", "在线性时间和常量额外空间内找出最小缺失正整数。", "first-missing-positive"),
    ("矩阵置零", "Set Matrix Zeroes", "中等", "数组/矩阵", "若矩阵某格为零，将该格所在行和列都置为零。", "set-matrix-zeroes"),
    ("螺旋矩阵", "Spiral Matrix", "中等", "数组/矩阵", "按从外到内的顺时针顺序遍历矩阵。", "spiral-matrix"),
    ("旋转图像", "Rotate Image", "中等", "数组/矩阵", "原地将方阵顺时针旋转九十度。", "rotate-image"),
    ("搜索二维矩阵 II", "Search a 2D Matrix II", "中等", "数组/矩阵/二分查找", "在行列均递增的矩阵中判断目标值是否存在。", "search-a-2d-matrix-ii"),
    ("相交链表", "Intersection of Two Linked Lists", "简单", "链表/双指针", "找出两条单链表开始共享的节点。", "intersection-of-two-linked-lists"),
    ("反转链表", "Reverse Linked List", "简单", "链表", "将单链表的节点顺序完全反转。", "reverse-linked-list"),
    ("回文链表", "Palindrome Linked List", "简单", "链表/双指针", "判断单链表的节点值序列是否左右对称。", "palindrome-linked-list"),
    ("环形链表", "Linked List Cycle", "简单", "链表/双指针", "判断单链表是否存在环。", "linked-list-cycle"),
    ("环形链表 II", "Linked List Cycle II", "中等", "链表/双指针", "若链表有环，返回环的入口节点。", "linked-list-cycle-ii"),
    ("合并两个有序链表", "Merge Two Sorted Lists", "简单", "链表/递归", "合并两条递增链表，结果仍按递增排列。", "merge-two-sorted-lists"),
    ("两数相加", "Add Two Numbers", "中等", "链表/数学", "以逆序链表表示两个非负整数，返回它们的和。", "add-two-numbers"),
    ("删除链表的倒数第 N 个结点", "Remove Nth Node From End of List", "中等", "链表/双指针", "移除单链表倒数第 n 个节点并返回头节点。", "remove-nth-node-from-end-of-list"),
    ("两两交换链表中的节点", "Swap Nodes in Pairs", "中等", "链表/递归", "每两个相邻节点交换一次，不能只交换节点值。", "swap-nodes-in-pairs"),
    ("K 个一组翻转链表", "Reverse Nodes in k-Group", "困难", "链表/递归", "每 k 个节点为一组反转，不足 k 个的尾部保持原样。", "reverse-nodes-in-k-group"),
    ("随机链表的复制", "Copy List with Random Pointer", "中等", "链表/哈希", "深拷贝包含 next 与 random 指针的链表。", "copy-list-with-random-pointer"),
    ("排序链表", "Sort List", "中等", "链表/排序", "在指定复杂度要求下对单链表进行升序排序。", "sort-list"),
    ("合并 K 个升序链表", "Merge k Sorted Lists", "困难", "链表/分治/堆", "合并多条升序链表并保持整体有序。", "merge-k-sorted-lists"),
    ("LRU 缓存", "LRU Cache", "中等", "设计/哈希/链表", "设计固定容量缓存：读写均为常数时间，满时淘汰最久未使用项。", "lru-cache"),
    ("二叉树的中序遍历", "Binary Tree Inorder Traversal", "简单", "树/栈/递归", "按左子树、根、右子树的次序遍历二叉树。", "binary-tree-inorder-traversal"),
    ("二叉树的最大深度", "Maximum Depth of Binary Tree", "简单", "树/深度优先搜索", "求根节点到最深叶子节点路径中的节点数量。", "maximum-depth-of-binary-tree"),
    ("翻转二叉树", "Invert Binary Tree", "简单", "树/深度优先搜索", "交换树中每一个节点的左右孩子。", "invert-binary-tree"),
    ("对称二叉树", "Symmetric Tree", "简单", "树/深度优先搜索", "判断二叉树是否以根节点为轴镜像对称。", "symmetric-tree"),
    ("二叉树的直径", "Diameter of Binary Tree", "简单", "树/深度优先搜索", "求任意两节点路径中边数的最大值。", "diameter-of-binary-tree"),
    ("二叉树的层序遍历", "Binary Tree Level Order Traversal", "中等", "树/广度优先搜索", "按层从左到右返回二叉树节点值。", "binary-tree-level-order-traversal"),
    ("将有序数组转换为二叉搜索树", "Convert Sorted Array to Binary Search Tree", "简单", "树/二分", "用递增数组构造一棵高度平衡的二叉搜索树。", "convert-sorted-array-to-binary-search-tree"),
    ("验证二叉搜索树", "Validate Binary Search Tree", "中等", "树/深度优先搜索", "判断整棵树是否满足二叉搜索树的严格大小关系。", "validate-binary-search-tree"),
    ("二叉搜索树中第 K 小的元素", "Kth Smallest Element in a BST", "中等", "树/栈", "找出二叉搜索树中按升序排列的第 k 小元素。", "kth-smallest-element-in-a-bst"),
    ("二叉树的右视图", "Binary Tree Right Side View", "中等", "树/广度优先搜索", "从右侧观察时，返回每层最右边能看到的节点。", "binary-tree-right-side-view"),
    ("二叉树展开为链表", "Flatten Binary Tree to Linked List", "中等", "树/深度优先搜索", "原地将二叉树按先序遍历顺序改造成右向链表。", "flatten-binary-tree-to-linked-list"),
    ("从前序与中序遍历序列构造二叉树", "Construct Binary Tree from Preorder and Inorder Traversal", "中等", "树/递归/哈希", "由前序和中序序列还原唯一的二叉树。", "construct-binary-tree-from-preorder-and-inorder-traversal"),
    ("路径总和 III", "Path Sum III", "中等", "树/前缀和", "统计树中向下路径的节点值之和等于目标值的数量。", "path-sum-iii"),
    ("二叉树的最近公共祖先", "Lowest Common Ancestor of a Binary Tree", "中等", "树/深度优先搜索", "找出二叉树中两个指定节点的最低共同祖先。", "lowest-common-ancestor-of-a-binary-tree"),
    ("二叉树中的最大路径和", "Binary Tree Maximum Path Sum", "困难", "树/动态规划", "求树中任意起止节点路径的最大节点值和。", "binary-tree-maximum-path-sum"),
    ("岛屿数量", "Number of Islands", "中等", "图/深度优先搜索", "统计网格中由相邻陆地组成的岛屿个数。", "number-of-islands"),
    ("腐烂的橘子", "Rotting Oranges", "中等", "图/广度优先搜索", "计算腐烂从初始位置扩散到所有新鲜橘子所需的最短时间。", "rotting-oranges"),
    ("课程表", "Course Schedule", "中等", "图/拓扑排序", "根据先修关系判断所有课程能否完成。", "course-schedule"),
    ("实现 Trie (前缀树)", "Implement Trie", "中等", "设计/字典树", "实现插入单词、查询单词和查询前缀三类操作。", "implement-trie-prefix-tree"),
    ("单词搜索", "Word Search", "中等", "数组/回溯", "在字符网格中沿相邻格寻找能否拼出目标单词。", "word-search"),
    ("分割等和子集", "Partition Equal Subset Sum", "中等", "动态规划", "判断数组是否可分成元素和相等的两个子集。", "partition-equal-subset-sum"),
    ("电话号码的字母组合", "Letter Combinations of a Phone Number", "中等", "哈希/回溯/字符串", "按电话键盘映射列举数字串可能表示的所有字母组合。", "letter-combinations-of-a-phone-number"),
    ("组合总和", "Combination Sum", "中等", "数组/回溯", "从候选数中可重复选取数字，找出和等于目标的全部组合。", "combination-sum"),
    ("括号生成", "Generate Parentheses", "中等", "字符串/回溯", "生成指定对数的所有有效括号字符串。", "generate-parentheses"),
    ("单词拆分", "Word Break", "中等", "哈希/动态规划/字符串", "判断字符串能否由字典中的单词拼接而成。", "word-break"),
    ("全排列", "Permutations", "中等", "数组/回溯", "返回互不相同元素的全部排列方式。", "permutations"),
    ("子集", "Subsets", "中等", "数组/回溯", "返回数组所有可能的子集组合。", "subsets"),
    ("搜索插入位置", "Search Insert Position", "简单", "数组/二分查找", "在有序数组中找目标位置；不存在时给出应插入的位置。", "search-insert-position"),
    ("搜索二维矩阵", "Search a 2D Matrix", "中等", "数组/二分查找/矩阵", "在整体有序排列的二维矩阵中搜索目标值。", "search-a-2d-matrix"),
    ("在排序数组中查找元素的第一个和最后一个位置", "Find First and Last Position of Element in Sorted Array", "中等", "数组/二分查找", "找出目标在递增数组中连续出现区间的两个端点。", "find-first-and-last-position-of-element-in-sorted-array"),
    ("搜索旋转排序数组", "Search in Rotated Sorted Array", "中等", "数组/二分查找", "在经过旋转且无重复值的有序数组中查找目标索引。", "search-in-rotated-sorted-array"),
    ("寻找旋转排序数组中的最小值", "Find Minimum in Rotated Sorted Array", "中等", "数组/二分查找", "找出无重复旋转递增数组中的最小元素。", "find-minimum-in-rotated-sorted-array"),
    ("有效的括号", "Valid Parentheses", "简单", "字符串/栈", "判断括号字符串的开闭顺序与配对关系是否有效。", "valid-parentheses"),
    ("最小栈", "Min Stack", "中等", "设计/栈", "设计支持常数时间获取当前最小值的栈。", "min-stack"),
    ("字符串解码", "Decode String", "中等", "字符串/栈", "将带重复次数和嵌套方括号的编码字符串展开。", "decode-string"),
    ("每日温度", "Daily Temperatures", "中等", "数组/栈", "对每天给出还要等待几天才会遇到更高温度。", "daily-temperatures"),
    ("柱状图中最大的矩形", "Largest Rectangle in Histogram", "困难", "数组/栈", "在柱状图中寻找面积最大的连续矩形。", "largest-rectangle-in-histogram"),
    ("爬楼梯", "Climbing Stairs", "简单", "动态规划", "每次走一或两级台阶，计算到达第 n 级的方案数。", "climbing-stairs"),
    ("杨辉三角", "Pascal's Triangle", "简单", "数组/动态规划", "生成前若干行杨辉三角。", "pascals-triangle"),
    ("打家劫舍", "House Robber", "中等", "数组/动态规划", "在不能偷相邻房屋的条件下取得最大金额。", "house-robber"),
    ("完全平方数", "Perfect Squares", "中等", "动态规划/广度优先搜索", "求和为 n 所需的完全平方数的最少数量。", "perfect-squares"),
    ("零钱兑换", "Coin Change", "中等", "数组/动态规划", "用给定硬币凑出目标金额，求最少硬币数。", "coin-change"),
    ("N 皇后", "N-Queens", "困难", "数组/回溯", "将 n 个皇后放在 n×n 棋盘上，使任意两个皇后不同行、列或斜线，返回所有布局。", "n-queens"),
    ("最长递增子序列", "Longest Increasing Subsequence", "中等", "数组/二分查找/动态规划", "求严格递增子序列可达到的最大长度。", "longest-increasing-subsequence"),
    ("乘积最大子数组", "Maximum Product Subarray", "中等", "数组/动态规划", "求连续子数组元素乘积的最大值。", "maximum-product-subarray"),
    ("分割回文串", "Palindrome Partitioning", "中等", "字符串/回溯/动态规划", "把字符串切分成若干回文子串，返回所有方案。", "palindrome-partitioning"),
    ("最长有效括号", "Longest Valid Parentheses", "困难", "字符串/栈/动态规划", "找出最长的连续有效括号子串长度。", "longest-valid-parentheses"),
    ("不同路径", "Unique Paths", "中等", "数学/动态规划", "只能向右或向下移动时，计算到达网格终点的路径数。", "unique-paths"),
    ("最小路径和", "Minimum Path Sum", "中等", "数组/动态规划/矩阵", "只能向右或向下移动，求从左上到右下的最小路径和。", "minimum-path-sum"),
    ("最长回文子串", "Longest Palindromic Substring", "中等", "字符串/动态规划", "找出字符串中长度最长的连续回文片段。", "longest-palindromic-substring"),
    ("最长公共子序列", "Longest Common Subsequence", "中等", "字符串/动态规划", "求两个字符串可共享且保持各自相对顺序的最长序列长度。", "longest-common-subsequence"),
    ("编辑距离", "Edit Distance", "中等", "字符串/动态规划", "用插入、删除、替换把一个词变成另一个词所需的最少操作。", "edit-distance"),
    ("买卖股票的最佳时机", "Best Time to Buy and Sell Stock", "简单", "数组/动态规划", "仅进行一次买入和卖出，求能取得的最大利润。", "best-time-to-buy-and-sell-stock"),
    ("前 K 个高频元素", "Top K Frequent Elements", "中等", "数组/哈希/堆", "按元素在数组中出现的次数，返回频率最高的 k 个不同元素。", "top-k-frequent-elements"),
    ("数据流的中位数", "Find Median from Data Stream", "困难", "设计/堆", "设计一个结构，连续加入整数并支持查询当前所有整数的中位数。", "find-median-from-data-stream"),
    ("跳跃游戏", "Jump Game", "中等", "数组/贪心/动态规划", "判断能否从数组第一个位置到达最后一个位置。", "jump-game"),
    ("跳跃游戏 II", "Jump Game II", "中等", "数组/贪心", "在保证可达的条件下，求到达末尾的最少跳跃次数。", "jump-game-ii"),
    ("数组中的第 K 个最大元素", "Kth Largest Element in an Array", "中等", "数组/堆/快速选择", "按数值降序排列数组后返回第 k 个元素，重复值也要计数。", "kth-largest-element-in-an-array"),
    ("颜色分类", "Sort Colors", "中等", "数组/双指针/排序", "原地重排只包含三种颜色标记的数组，使相同颜色聚集且顺序正确。", "sort-colors"),
    ("下一个排列", "Next Permutation", "中等", "数组/双指针", "原地将数字序列调整为字典序中紧接的下一个排列；不存在时转为最小排列。", "next-permutation"),
    ("寻找重复数", "Find the Duplicate Number", "中等", "数组/双指针/二分查找", "在包含一个重复数字的受限整数数组中找出那个重复值。", "find-the-duplicate-number"),
    ("多数元素", "Majority Element", "简单", "数组/哈希/投票算法", "找出在整数数组中出现次数超过一半的元素。", "majority-element"),
    ("只出现一次的数字", "Single Number", "简单", "数组/位运算", "除一个元素外其他元素都出现两次，找出唯一只出现一次的元素。", "single-number"),
    ("划分字母区间", "Partition Labels", "中等", "哈希/双指针/贪心", "把字符串切成尽可能多的片段，使每个字母只出现在一个片段中。", "partition-labels"),
    ("寻找两个正序数组的中位数", "Median of Two Sorted Arrays", "困难", "数组/二分查找/分治", "给定两个已升序排列的数组，求它们合并后的中位数。", "median-of-two-sorted-arrays"),
)

PROBLEMS: Final[tuple[Problem, ...]] = tuple(
    _make(index, *item) for index, item in enumerate(_RAW, start=1)
)

assert len(PROBLEMS) == 100
assert len({problem.slug for problem in PROBLEMS}) == 100





