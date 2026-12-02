"""Beginner-friendly data-structure hints, separate from official statements."""
from __future__ import annotations

from problems import PROBLEMS, Problem

CONCEPTS = {
    "数组": "数组：可通过下标直接读取元素；留意下标从 0 开始以及原地修改。",
    "哈希": "哈希表/集合：用键快速查询是否出现过、记录下标或累计次数。",
    "双指针": "双指针：在序列两侧或同一方向维护两个位置，借助位置关系减少重复查找。",
    "排序": "排序：先把相关值放在一起，使去重、合并或按大小查找更容易。",
    "字符串": "字符串：区分连续的子串和允许跳过字符的子序列。",
    "滑动窗口": "滑动窗口：用左右边界维护一段连续区间，边移动边更新窗口状态。",
    "前缀和": "前缀和：记录每个位置之前的累计和，从而快速求某段区间的和。",
    "动态规划": "动态规划：定义子问题的结果，找到它与较小子问题之间的关系。",
    "矩阵": "矩阵：用行和列定位元素，移动时先检查是否越界。",
    "链表": "链表：节点通过 next 相连；改变链接前通常需要保存下一节点。",
    "树": "二叉树：一个节点最多有左右两个子节点；可按深度或按层遍历。",
    "图": "图：把位置或课程看作节点，用边表示邻接或先修关系。",
    "深度优先搜索": "深度优先搜索：沿一条路径走到底再回退，注意访问标记和递归终止条件。",
    "广度优先搜索": "广度优先搜索：用队列按层扩展，适合求步数或处理同时扩散。",
    "栈": "栈：后进入的元素先取出，适合配对或处理尚未完成的状态。",
    "队列": "队列：先进入的元素先取出，常用于逐层遍历。",
    "回溯": "回溯：逐步选择、继续尝试，返回时撤销本次选择。",
    "二分查找": "二分查找：利用有序性，每次排除一半不可能的范围。",
    "堆": "堆/优先队列：快速取出当前最小或最大的候选值。",
    "贪心": "贪心：每一步优先作当前看来最有利的选择，思考为何不会错过最优解。",
    "递归": "递归：先解决规模更小的子问题，再合成当前问题的答案。",
    "设计": "数据结构设计：先确定每个操作要维护哪些状态以及如何快速更新。",
    "字典树": "前缀树：沿字符逐层分支，同时区分完整单词与普通前缀。",
    "位运算": "位运算：异或等操作能使成对出现的值相互抵消。",
    "原地哈希": "原地哈希：尝试把数字放到它应该对应的下标位置，避免额外开大数组。",
    "数学": "数学：把数量、位置或状态转化成公式，特别留意边界与溢出。",
    "分治": "分治：把较大输入拆成相互独立的小问题，再合并结果。",
}

# Short independent examples. Keep these runnable and separate from the problem solution.
PYTHON_EXAMPLES = {
    "数组": "nums = [4, 7, 9]\nprint(nums[1])  # 7",
    "哈希": "counts = {}\nfor value in [2, 2, 5]:\n    counts[value] = counts.get(value, 0) + 1\nprint(counts[2])  # 2",
    "双指针": "nums = [1, 2, 3]\nleft, right = 0, len(nums) - 1\nprint(nums[left], nums[right])",
    "排序": "nums = [3, 1, 2]\nordered = sorted(nums)  # 原列表不变\nprint(ordered)",
    "字符串": "text = 'python'\nprint(text[1:4])  # 'yth'，连续片段",
    "滑动窗口": "nums = [2, 4, 6, 8]\nleft, right = 1, 3\nprint(nums[left:right])  # [4, 6]",
    "前缀和": "nums = [2, 4, 6]\nprefix = [0]\nfor x in nums:\n    prefix.append(prefix[-1] + x)\nprint(prefix[3] - prefix[1])  # 4 + 6",
    "动态规划": "dp = [0] * 4\ndp[0] = 1\nfor i in range(1, 4):\n    dp[i] = dp[i - 1] + 1\nprint(dp)",
    "矩阵": "grid = [[1, 2], [3, 4]]\nrow, col = 1, 0\nprint(grid[row][col])  # 3",
    "链表": "class ListNode:\n    def __init__(self, val, next=None):\n        self.val, self.next = val, next\nhead = ListNode(1, ListNode(2))\nprint(head.next.val)  # 2",
    "树": "class TreeNode:\n    def __init__(self, val, left=None, right=None):\n        self.val, self.left, self.right = val, left, right\nroot = TreeNode(1, TreeNode(2), TreeNode(3))\nprint(root.left.val)  # 2",
    "图": "graph = {0: [1, 2], 1: [0], 2: [0]}\nprint(graph[0])  # 节点 0 的邻居",
    "深度优先搜索": "graph = {0: [1], 1: []}\ndef dfs(node):\n    print(node)\n    for neighbor in graph[node]:\n        dfs(neighbor)\ndfs(0)",
    "广度优先搜索": "from collections import deque\ngraph = {0: [1], 1: []}\nqueue = deque([0])\nwhile queue:\n    node = queue.popleft()\n    queue.extend(graph[node])",
    "栈": "stack = []\nstack.append('(')  # 入栈\nprint(stack.pop())  # 后进先出",
    "队列": "from collections import deque\nqueue = deque([1, 2])\nqueue.append(3)\nprint(queue.popleft())  # 先进先出",
    "回溯": "path = []\npath.append(1)  # 做选择\nprint(path)\npath.pop()  # 撤销选择",
    "二分查找": "from bisect import bisect_left\nnums = [1, 3, 5]\nprint(bisect_left(nums, 4))  # 可插入的位置 2",
    "堆": "import heapq\nheap = []\nheapq.heappush(heap, 3)\nheapq.heappush(heap, 1)\nprint(heapq.heappop(heap))  # 最小值 1",
    "贪心": "choices = [3, 1, 2]\nsmallest = min(choices)  # 局部选择示意\nprint(smallest)",
    "递归": "def countdown(n):\n    if n == 0:\n        return\n    print(n)\n    countdown(n - 1)\ncountdown(2)",
    "设计": "class Counter:\n    def __init__(self):\n        self.value = 0\n    def add(self):\n        self.value += 1\nbox = Counter()\nbox.add()\nprint(box.value)",
    "字典树": "trie = {}\nnode = trie\nfor char in 'cat':\n    node = node.setdefault(char, {})\nnode['#'] = True  # 单词结束标记",
    "位运算": "value = 5 ^ 5  # 相同值异或后变为 0\nprint(value)",
    "原地哈希": "nums = [2, 1, 3]\nnums[0], nums[1] = nums[1], nums[0]\nprint(nums)  # 直接调整原列表",
    "数学": "n = 7\nquotient, remainder = divmod(n, 3)\nprint(quotient, remainder)  # 2, 1",
    "分治": "def total(nums):\n    if len(nums) <= 1:\n        return sum(nums)\n    mid = len(nums) // 2\n    return total(nums[:mid]) + total(nums[mid:])\nprint(total([1, 2, 3]))",
}

STRATEGIES = {
    "two-sum": "先问自己：如果已经知道当前数，还缺多少才能得到目标？之前见过这个数吗？",
    "3sum": "排序后固定一个位置，再在剩余区间两侧寻找另外两个数；注意相同数值的去重。",
    "subarray-sum-equals-k": "思考当前累计和与之前某个累计和之差在什么情况下恰好为 k。",
    "lru-cache": "同时考虑按键快速定位与按使用时间维护顺序，两种需求可由两种结构合作完成。",
    "linked-list-cycle": "让两个位置以不同速度沿 next 前进，它们的相遇意味着什么？",
    "linked-list-cycle-ii": "先判断是否有环，再思考相遇位置与环入口的距离关系。",
    "binary-tree-inorder-traversal": "访问当前节点之前先处理左子树；若不用递归，可用栈记住返回的位置。",
    "convert-sorted-array-to-binary-search-tree": "尽量让左右两边的元素数量接近，避免树的一侧明显更深。",
    "find-median-from-data-stream": "尝试分别维护较小一半和较大一半，使两边数量最多相差一个。",
    "median-of-two-sorted-arrays": "中位数与左右两侧元素数量相关；想想怎样在两个有序数组中找到一个合法的分割。",
    "top-k-frequent-elements": "先统计各数字的频次，再考虑怎样只保留频次最高的 k 个。",
    "n-queens": "每一行只能放一个皇后；逐行选择列号，并检查列与两条斜线是否冲突。",
    "word-search": "从可能的起点尝试搜索；一条路径走不通时，撤销这个格子的访问标记。",
    "minimum-window-substring": "当窗口刚好覆盖目标的全部字符时，试着从左边收缩以得到更短的窗口。",
    "longest-consecutive-sequence": "只有一个数是某段连续区间的起点时，才从它向后计数。",
    "course-schedule": "想象课程之间有方向的箭头；能否找到一种顺序让每条箭头的前提先发生？",
    "trapping-rain-water": "某位置能存多少水，取决于它左右两侧最高挡板中较矮的一块。",
    "largest-rectangle-in-histogram": "当柱子高度下降时，之前较高柱子的最大延伸范围可能已经确定。",
}


def hint_for(problem: Problem) -> str:
    lines = ["可能用到的数据结构"]
    topics = [tag for tag in problem.tags if tag in CONCEPTS]
    for tag in topics[:3]:
        lines.extend(("", CONCEPTS[tag], "Python 示例：", PYTHON_EXAMPLES[tag]))
    if not topics:
        lines.append("先观察输入如何组织，再选择能方便查找或记录状态的结构。")
    lines.extend(("", "思考方向", STRATEGIES.get(problem.slug, f"先用示例走一遍：{problem.summary} 再考虑空输入、重复值和边界位置。")))
    return "\n".join(lines)


assert len(PROBLEMS) == 100


