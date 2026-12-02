"""Original learning descriptions and explicit local input conventions."""
from __future__ import annotations

from full_statements import STATEMENTS
from practice_cases import CASES
from problems import Problem


# Local practice format intentionally avoids depending on LeetCode's private judge.
_GUIDANCE = {
    "two-sum": "返回两个不同位置组成的索引列表，索引从 0 开始；同一元素不能使用两次。保证示例答案唯一。",
    "group-anagrams": "同组字符串字符种类及次数完全一致；外层分组及组内顺序不影响判定。",
    "longest-consecutive-sequence": "连续指的是数值相差 1，不要求原数组中的位置相邻；重复值不增加长度。",
    "move-zeroes": "将原列表的非零值按原先顺序集中到前方，尾部补零；本地接受返回新列表或原地修改。",
    "container-with-most-water": "两侧柱高取较小者乘以两柱间的索引距离，返回所有选择中的最大面积。",
    "3sum": "每个三元组需要三个不同下标且数值之和为零；组合及结果的排列顺序不影响判定。",
    "trapping-rain-water": "每格可存水量由其左、右最高柱中较低的一侧决定，再减去当前柱高；求所有格总量。",
    "minimum-window-substring": "必须覆盖目标串每种字符的出现次数；没有符合条件的子串时返回空字符串。",
    "merge-intervals": "每个区间为 [起点, 终点]，端点相接算重叠；返回按起点升序排列的合并结果。",
    "rotate-array": "返回旋转后的列表或直接修改输入列表；当步数超过列表长度时循环取余。",
    "set-matrix-zeroes": "返回修改后的二维数组或直接原地修改；一个零会影响其原来所在的整行与整列。",
    "rotate-image": "返回旋转后的矩阵或直接修改传入矩阵；输入是正方形。",
    "intersection-of-two-linked-lists": "本地传入 a独有前缀、b独有前缀、共享尾部三个列表；仅第三个列表非空时链表相交，返回共享尾部首元素的值，否则返回 None。此接口不检查真实节点身份。",
    "linked-list-cycle": "第二个参数 pos 是尾节点所指向的节点索引，-1 表示无环；返回布尔值。",
    "linked-list-cycle-ii": "第二个参数 pos 是环入口索引，-1 表示无环；返回入口索引，无环返回 -1。",
    "add-two-numbers": "用低位在前的数字列表表示整数，如 [2,4,3] 代表 342；返回同样低位在前的结果列表。",
    "copy-list-with-random-pointer": "列表每项为 [值, random索引]；None 代表空指针。返回深拷贝链表序列化后的同形列表。",
    "merge-k-sorted-lists": "输入为多个递增数字列表组成的列表；返回一个递增数字列表。",
    "lru-cache": "输入容量和操作列表。每项为 [\"put\",键,值] 或 [\"get\",键]；仅收集 get 返回值，未找到用 -1。",
    "binary-tree-inorder-traversal": "树用层序列表表示，None 表示缺失节点；中序遍历顺序为左、根、右。",
    "convert-sorted-array-to-binary-search-tree": "输入递增列表；返回任意高度平衡的搜索树，序列化为层序列表，尾部多余的 None 可省略。",
    "invert-binary-tree": "输入输出均用层序列表表示树（None 为空节点）；交换每个实际节点的左右子树。",
    "flatten-binary-tree-to-linked-list": "本地输入层序树列表，返回按先序遍历排列的节点值列表；此接口不检查是否真的原地改写树节点。",
    "construct-binary-tree-from-preorder-and-inorder-traversal": "输入前序与中序的数值列表，节点值互不相同；输出层序树列表（None 代表空位）。",
    "lowest-common-ancestor-of-a-binary-tree": "输入层序树列表和两个存在的节点值，返回其最近公共祖先的节点值；样例中节点值不重复。",
    "number-of-islands": "输入为字符串行组成的网格；'1' 是陆地、'0' 是水，仅上、下、左、右相邻视为连通。",
    "implement-trie-prefix-tree": "输入操作列表；insert 不产生输出，search 和 startsWith 依序产生布尔值列表。",
    "min-stack": "输入操作列表；push/pop 不产生输出，top/getMin 的返回值按操作顺序组成列表。",
    "merge-sorted-array": "参数依次为 nums1,m,nums2,n；nums1 最后 n 个位置是占位符。本地允许返回合并列表或直接修改 nums1。",
    "sort-colors": "列表仅含 0、1、2；本地允许返回排序列表或直接修改输入。",
    "next-permutation": "从右往左找到下一个字典序排列；若当前已经最大，则重置为最小排列；可返回新列表或原地修改。",
    "pascals-triangle": "输入行数，返回从 [1] 开始的指定行数，内层元素等于上一行相邻两数之和。",
    "word-search": "只能按上下左右移动到相邻格，每个格子在同一次寻找中最多使用一次。",
    "letter-combinations-of-a-phone-number": "数字按传统电话键盘对应 2:abc ... 9:wxyz；结果的排列顺序不影响判定。",
    "combination-sum": "候选值可以重复使用；不同组合的元素顺序和各组合间顺序不影响判定。",
    "generate-parentheses": "只生成每个前缀中右括号数量不超过左括号数量的平衡结果；顺序不影响判定。",
    "permutations": "每个结果必须包含输入的全部元素且仅使用一次；排列列表的外层顺序不影响判定。",
    "subsets": "空集也算子集；每个输入元素最多取一次，内层及外层顺序不影响判定。",
    "word-break-ii": "单词可反复使用，返回所有可行句子，词间用一个空格分隔；结果顺序不影响判定。",
    "palindrome-partitioning": "每个子串必须从原字符串连续截取且是回文；各分割方案的顺序不影响判定。",
    "longest-palindromic-substring": "连续子串正向和反向读相同；若有多个最长答案，本地样例只选择答案唯一的输入。",
    "meeting-rooms-ii": "区间为 [开始,结束]；会议在结束时刻释放房间，同一时刻开始的会议可以复用。",
}

_GUIDANCE.update({
    "longest-consecutive-sequence": "例如 3、4、5 构成长度为 3 的连续序列，即使它们在数组中不相邻也算；重复值只计一次。",
    "longest-substring-without-repeating-characters": "子串必须连续；遇到重复字符时，寻找不包含重复字符的最长窗口长度。",
    "find-all-anagrams-in-a-string": "对源串每个长度与模式串相同的连续窗口检查字符及其次数是否一致，返回所有从 0 开始的起点。",
    "subarray-sum-equals-k": "子数组是连续的一段，可以出现负数；不同起止位置应分别计数。",
    "sliding-window-maximum": "固定窗口长度为第二个参数 k；窗口每次向右移动一个位置，输出每一步的最大值。",
    "maximum-subarray": "必须选择至少一个相邻元素，允许负数；返回最大和而不是子数组本身。",
    "product-of-array-except-self": "结果第 i 项等于除了第 i 项之外所有数字的乘积；输入可能包含 0，不能直接除法。",
    "first-missing-positive": "只考虑从 1 开始的正整数，忽略零和负数；返回最小的未出现正数。",
    "spiral-matrix": "沿上边、右边、下边、左边逐层收缩边界，返回依次访问到的数字列表。",
    "search-a-2d-matrix-ii": "每行从左到右递增，每列从上到下递增；返回目标是否在任意位置出现。",
    "reverse-linked-list": "将头节点变为尾节点；本地以数值列表表示节点顺序，返回倒序后的列表。",
    "palindrome-linked-list": "依次读取链表值；如果从左到右与从右到左完全一致，返回 True，否则 False。",
    "merge-two-sorted-lists": "两个输入列表各自已升序排列；返回同时包含所有节点值的升序列表。",
    "remove-nth-node-from-end-of-list": "n 从尾节点算作第 1 个；删除对应值后返回剩余节点的列表。",
    "swap-nodes-in-pairs": "交换第 1、2 个节点，然后交换第 3、4 个节点；若剩下单个节点，保持原位。",
    "reverse-nodes-in-k-group": "每凑齐 k 个相邻节点则反转该组；最后不足 k 个节点原样保留。",
    "sort-list": "输入是链表值从头到尾的列表，输出升序排列后的链表值列表。",
    "maximum-depth-of-binary-tree": "空树深度为 0；每沿着一条边到下层，路径上的节点数增加 1。",
    "symmetric-tree": "镜像比较左右子树：对应位置的节点值相等，并且空节点的位置也一致。",
    "diameter-of-binary-tree": "任意两节点的最长路径不一定经过根；返回路径经过的边数而非节点数。",
    "binary-tree-level-order-traversal": "从根开始逐层读取，层内顺序从左到右，返回由每层节点值列表构成的列表。",
    "validate-binary-search-tree": "每个节点的左侧所有值必须严格小于它，右侧所有值必须严格大于它；不允许重复。",
    "kth-smallest-element-in-a-bst": "二叉搜索树的中序遍历会得到升序值列表，返回其中第 k 个（k 从 1 开始）。",
    "binary-tree-right-side-view": "按层从上到下，每层仅保留最右侧可见的节点值。",
    "path-sum-iii": "路径只能从父到子向下走，可从任意节点出发且不必到叶子，统计和值为目标的路径数。",
    "binary-tree-maximum-path-sum": "路径可从任意节点开始到任意节点结束，但不能重复经过节点；返回路径节点值总和的最大值。",
    "rotting-oranges": "每过一分钟，腐烂会同时传到上下左右的新鲜橘子；全部变烂所需分钟数，无法完成返回 -1。",
    "course-schedule": "课程数量是第一个参数；每对 [a,b] 表示学 a 前要先学 b，存在依赖环则返回 False。",
    "partition-equal-subset-sum": "每个元素只能分入两个子集之一；两个子集元素和相同返回 True。",
    "combination-sum": "每个候选正整数可选任意次；返回所有加和为目标值的不同组合。",
    "word-break": "第二个参数是允许使用的词列表；词可重复使用，能完整拼出字符串返回 True。",
    "search-insert-position": "给定严格递增数组；存在目标则返回索引，否则返回保持有序的插入索引，从 0 开始。",
    "search-a-2d-matrix": "各行递增，且下一行的第一个元素大于上一行的最后一个；判断目标是否存在。",
    "find-first-and-last-position-of-element-in-sorted-array": "目标出现时返回最左和最右下标 [左,右]；不存在时返回 [-1,-1]。",
    "search-in-rotated-sorted-array": "原本严格递增且无重复的数组被旋转；存在目标返回其当前下标，否则返回 -1。",
    "find-minimum-in-rotated-sorted-array": "严格递增且无重复的数组旋转后，返回数值最小的元素。",
    "valid-parentheses": "三种括号 ()、[]、{} 必须按类型正确配对，且最后开的括号应先闭合。",
    "decode-string": "数字表示后续方括号中片段重复的次数，括号可嵌套；返回解码后的字符串。",
    "daily-temperatures": "第 i 项表示从当天开始要过多少天才会出现更高温度；以后都没有则填 0。",
    "largest-rectangle-in-histogram": "从若干连续柱子中选一段，其可构成矩形的高度为该段最矮柱的高度，返回最大面积。",
    "climbing-stairs": "一次只能向上走 1 或 2 级；不同的步数排列算不同走法，返回总走法数。",
    "house-robber": "同一天不能选择相邻的两间房屋；返回能取得的最大金额，允许跳过任意房屋。",
    "perfect-squares": "完全平方数包括 1、4、9 等；可以重复使用，返回凑出给定正整数所需的最少个数。",
    "coin-change": "每种硬币可以使用任意枚；返回凑出金额的最少硬币数，无法凑出则返回 -1。",
    "longest-increasing-subsequence": "子序列保持原始相对顺序但可以跳过元素；相邻选中值必须严格递增。",
    "maximum-product-subarray": "选出至少一个连续元素，负数可能使最大和最小乘积互换；返回最大乘积。",
    "longest-valid-parentheses": "选出最长的连续片段，使其中所有圆括号可以完全正确匹配；返回片段长度。",
    "unique-paths": "从网格左上角走到右下角，每步只能向右或向下；两个参数分别是行数和列数。",
    "minimum-path-sum": "每次只能向右或向下；经过的每个格子数值计入总和，求从左上到右下最小和。",
    "longest-common-subsequence": "不要求连续，但每个字符串中选出的字符顺序必须保持不变；返回最长长度。",
    "edit-distance": "一次操作可以插入、删除或替换一个字符；返回从第一个字符串变成第二个的最少操作数。",
    "best-time-to-buy-and-sell-stock": "只允许买入一次和在之后卖出一次；如果所有交易都会亏损，返回 0。",
    "best-time-to-buy-and-sell-stock-ii": "允许多次买卖，但任意时刻最多持有一股；返回能得到的最大总利润。",
    "best-time-to-buy-and-sell-stock-iii": "最多完成两次买入卖出，不得同时持有两股；返回最大总利润。",
    "jump-game": "第 i 个数字表示从该位置最多能向右跳多少格，判断能否到达最后一个索引。",
    "jump-game-ii": "第 i 个数字是最大跳跃长度；输入保证能抵达末尾，求所需最少跳跃次数。",
    "find-the-duplicate-number": "数组长度为 n+1 且值在 1 到 n 之间；恰有一个重复值，返回该值。",
    "missing-number": "输入包含 0 到 n 中恰好 n 个不同数字，返回唯一缺失的数字。",
    "single-number": "除了一个数字只出现一次，其余数字都恰好出现两次；返回只出现一次的数字。",
    "partition-labels": "每个字母只能归属一个片段；尽量切分更多片段，返回各片段的长度列表。",
})

TREE_SLUGS = {
    "binary-tree-inorder-traversal", "maximum-depth-of-binary-tree", "invert-binary-tree",
    "symmetric-tree", "diameter-of-binary-tree", "binary-tree-level-order-traversal",
    "validate-binary-search-tree", "kth-smallest-element-in-a-bst",
    "binary-tree-right-side-view", "flatten-binary-tree-to-linked-list",
    "path-sum-iii", "lowest-common-ancestor-of-a-binary-tree", "binary-tree-maximum-path-sum",
    "construct-binary-tree-from-preorder-and-inorder-traversal",
}
LIST_SLUGS = {
    "reverse-linked-list", "palindrome-linked-list", "merge-two-sorted-lists",
    "remove-nth-node-from-end-of-list", "swap-nodes-in-pairs", "reverse-nodes-in-k-group", "sort-list",
    "add-two-numbers", "merge-k-sorted-lists",
}

_PARAMETERS = {
    "two-sum": ("nums", "target"), "find-all-anagrams-in-a-string": ("s", "p"),
    "subarray-sum-equals-k": ("nums", "k"), "sliding-window-maximum": ("nums", "k"),
    "minimum-window-substring": ("s", "t"), "rotate-array": ("nums", "k"),
    "search-a-2d-matrix-ii": ("matrix", "target"),
    "intersection-of-two-linked-lists": ("a独有前缀", "b独有前缀", "共享尾部"),
    "linked-list-cycle": ("节点值列表", "pos"), "linked-list-cycle-ii": ("节点值列表", "pos"),
    "merge-two-sorted-lists": ("list1", "list2"), "add-two-numbers": ("list1", "list2"),
    "remove-nth-node-from-end-of-list": ("head", "n"), "reverse-nodes-in-k-group": ("head", "k"),
    "lru-cache": ("capacity", "operations"),
    "kth-smallest-element-in-a-bst": ("root", "k"),
    "construct-binary-tree-from-preorder-and-inorder-traversal": ("preorder", "inorder"),
    "path-sum-iii": ("root", "targetSum"),
    "lowest-common-ancestor-of-a-binary-tree": ("root", "p的值", "q的值"),
    "course-schedule": ("numCourses", "prerequisites"), "word-search": ("board", "word"),
    "combination-sum": ("candidates", "target"), "word-break": ("s", "wordDict"),
    "search-insert-position": ("nums", "target"), "search-a-2d-matrix": ("matrix", "target"),
    "find-first-and-last-position-of-element-in-sorted-array": ("nums", "target"),
    "search-in-rotated-sorted-array": ("nums", "target"),
    "coin-change": ("coins", "amount"), "word-break-ii": ("s", "wordDict"),
    "unique-paths": ("m行", "n列"), "longest-common-subsequence": ("text1", "text2"),
    "edit-distance": ("word1", "word2"), "merge-sorted-array": ("nums1", "m", "nums2", "n"),
    "top-k-frequent-elements": ("nums", "k"),
    "kth-largest-element-in-an-array": ("nums", "k"),
    "median-of-two-sorted-arrays": ("nums1", "nums2"),
}

_EXPLANATIONS = {
    "two-sum": "2 与 7 相加等于 9，它们位于下标 2 和 3。",
    "group-anagrams": "eat、tea、ate 各含一个 a、e、t；tan 与 nat 同组；bat 单独一组。",
    "longest-consecutive-sequence": "1、2、3、4 都在数组中，能连成长度为 4 的一组，尽管输入次序被打乱。",
    "move-zeroes": "非零数依次为 1、3、2，先保留原顺序，再把两个零放到结尾。",
    "container-with-most-water": "下标 0 和 4 的竖线高度均为 2，宽 4，面积为 2×4=8，是最大面积。",
    "3sum": "-2+0+2=0，-1+0+1=0；这两组数值互不相同。",
    "trapping-rain-water": "两端高度 3 和 4 围住中间三个位置，积水依次是 3、2、3，总量为 8。",
    "longest-substring-without-repeating-characters": "pwwkew 中 wke 是长度为 3 的无重复连续片段；不能把不连续的字符拼起来。",
    "subarray-sum-equals-k": "两段单独的 [1] 与横跨三个元素的 [1,-1,1] 均满足要求，共三段。",
    "merge-intervals": "[1,4] 和 [2,5] 有重叠，合成 [1,5]；[8,9] 与其不相交。",
    "intersection-of-two-linked-lists": "两条链表分别先经过 [4,1] 和 [5,6]，然后指向同一段 [8,4,5]，交点值为 8。",
    "linked-list-cycle": "最后一个节点连回下标 1，沿 next 继续走会再次经过之前的节点。",
    "lru-cache": "读取 1 后，键 2 最久未被使用；插入键 3 时淘汰键 2，因此后续读取 2 得 -1。",
    "binary-tree-inorder-traversal": "先读根 1，再进入右子树：其中节点 2 的左孩子 3 要先读，得到 [1,3,2]。",
    "construct-binary-tree-from-preorder-and-inorder-traversal": "前序首元素 3 是根；中序将其左右划分为 [9] 和 [15,20,7]，继续递归还原两侧子树。",
    "lowest-common-ancestor-of-a-binary-tree": "节点值 5 和 1 分别位于根节点 3 的左右子树，因此最近共同祖先的值为 3。",
    "rotting-oranges": "每分钟只会从当前腐烂橘子传播到四邻格；这一网格在第 4 分钟全部腐烂。",
    "course-schedule": "想修 1 需先修 0，想修 0 又需先修 1，形成循环依赖。",
    "generate-parentheses": "一对括号只有 () 一种完整且匹配正确的排列。",
    "merge-sorted-array": "nums1 的末尾两个零只是预留空间；实际合并的是 [1,2,3] 和 [2,5]。",
    "valid-parentheses": "先闭合 [ ]，再闭合 ( )，类型和嵌套顺序都正确。",
    "longest-palindromic-substring": "cbbd 中的 bb 从正反两个方向读都相同，长度为 2。",
    "coin-change": "金额 11 可由 5+5+1 构成，共 3 枚；无法仅用 2 枚凑成。",
}

_EXPLANATIONS.update({
    "find-all-anagrams-in-a-string": "abab 中长度为 2 的窗口依次是 ab、ba、ab，三个窗口均含一个 a 和一个 b。",
    "sliding-window-maximum": "长度为 3 的窗口依次为 [2,1,3]、[1,3,4]、[3,4,0]，最大值依次为 3、4、4。",
    "minimum-window-substring": "BANC 包含 A、B、C 各至少一次，且再缩短就无法同时覆盖三种字符。",
    "maximum-subarray": "片段 [4,-1,2] 的和为 5，优于输入中的其他连续片段。",
    "rotate-array": "右移一次后，原来的末尾元素 4 移到最前，其余元素依次后移。",
    "product-of-array-except-self": "下标 0 的结果为 2×3×4=24；其余下标同理，均不乘本位元素。",
    "first-missing-positive": "1、3、4 已出现，最小未出现的正整数是 2。",
    "set-matrix-zeroes": "第一行第二列的 0 使整行和整列归零，原本的 3 保持不变。",
    "spiral-matrix": "先沿上边取 1、2、3，再取右边的 6，最后从下边向左取 5、4。",
    "rotate-image": "旋转后左下角的 3 来到左上角，原左上角的 1 来到右上角。",
    "search-a-2d-matrix-ii": "数字 6 位于最后一行中间位置，因此返回 True。",
    "reverse-linked-list": "节点原顺序是 1→2→3，反转指针后从新头节点开始依次为 3→2→1。",
    "palindrome-linked-list": "从左到右为 1、2、2、1，从右到左读取仍是这一序列。",
    "linked-list-cycle-ii": "尾节点指向下标 1 的节点，因此沿链表进入环时首先到达该位置。",
    "merge-two-sorted-lists": "两条有序链表的 1、3 与 2、4 交错合并，得到 1、2、3、4。",
    "add-two-numbers": "两条链表分别表示 342 和 465，和为 807，逆序数字为 [7,0,8]。",
    "remove-nth-node-from-end-of-list": "[1,2,3] 中倒数第二个节点是 2，删除后剩下 1 和 3。",
    "swap-nodes-in-pairs": "第一对节点 1、2 互换；末尾单独的节点 3 不动。",
    "reverse-nodes-in-k-group": "按两节点一组反转前四项，末尾孤立的 5 保持原样。",
    "copy-list-with-random-pointer": "新链表的两个节点值为 7、13，第二个节点的 random 仍指向新链表中下标为 0 的节点。",
    "sort-list": "将四个节点的值 4、1、3、2 按升序排列，得到 1、2、3、4。",
    "merge-k-sorted-lists": "把三条各自有序的列表合成一条，两个相同的 1 都要保留。",
    "maximum-depth-of-binary-tree": "从根 3 到叶子 15 或 7 的路径均经过三层节点。",
    "invert-binary-tree": "根的左右子树先交换，各子树内部每个节点的左右孩子也要交换。",
    "symmetric-tree": "根两边的 2 互为镜像，对应位置的 3 和 4 也分别相等。",
    "diameter-of-binary-tree": "从节点 4 经 2、1 到 3 的路径经过 3 条边，长于 4→2→5 的 2 条边。",
    "binary-tree-level-order-traversal": "根节点单独一层，下一层为 9、20，最下一层为 15、7。",
    "convert-sorted-array-to-binary-search-tree": "以中间值 2 作为根，两侧的 1 和 3 分别成为左右孩子，高度差为 0。",
    "validate-binary-search-tree": "节点 3 位于根 5 的右子树，却小于 5，违反整棵树的大小限制。",
    "kth-smallest-element-in-a-bst": "中序读取树中元素得到 [1,2,3,4]；排在第二的值是 2。",
    "binary-tree-right-side-view": "每层从右边看时依次看到 1、3、4，左侧其他节点被遮住。",
    "flatten-binary-tree-to-linked-list": "原树的先序访问次序为 1、2、3、4、5、6。",
    "path-sum-iii": "三条向下路径分别为 5→3、5→2→1、-3→11，和均为 8。",
    "binary-tree-maximum-path-sum": "从 15 经 20 到 7 的路径节点和为 42，不必经过根 -10。",
    "number-of-islands": "左上方相邻的三个 1 连成一岛，右下角的 1 与它们不连通。",
    "partition-equal-subset-sum": "可把 11 单独放一组，剩余 1+5+5 也是 11。",
    "letter-combinations-of-a-phone-number": "数字 2 对应 a、b、c，每次选一个字母，因此有三个单字母答案。",
    "combination-sum": "2+2+2+2、2+3+3 和 3+5 均为 8，且三种组合互不重复。",
    "word-break": "leetcode 可以在第四个字符后切开为 leet 与 code，两个词都在字典中。",
    "permutations": "两个不同元素只有 [1,2] 和 [2,1] 两种排列。",
    "subsets": "两个元素各有选或不选两种情况，共有空集、两个单元素集与全集。",
    "search-insert-position": "4 位于 3 与 5 之间，在下标 2 插入可保持数组升序。",
    "search-a-2d-matrix": "矩阵按行读取为 1、3、5、7；目标 5 出现在第二行开头。",
    "find-first-and-last-position-of-element-in-sorted-array": "2 连续出现在下标 1 与 2，分别是最左和最右位置。",
    "search-in-rotated-sorted-array": "目标 1 出现在当前数组的下标 3。",
    "find-minimum-in-rotated-sorted-array": "数组旋转后的升序部分从 1 开始，因此 1 是全局最小值。",
    "min-stack": "依次压入 2 和 1，最小值为 1；弹出 1 后栈顶是 2。",
    "decode-string": "内层 3[b] 得 bbb，外层再把 abbb 重复两次。",
    "daily-temperatures": "30 次日遇到 40；40 在两天后遇到 50；最后一天之后没有更高温。",
    "largest-rectangle-in-histogram": "高度为 5、6 的两根相邻柱子可组成高 5、宽 2、面积 10 的矩形。",
    "climbing-stairs": "到第 4 级可按 1+1+1+1、1+1+2、1+2+1、2+1+1、2+2 五种方式上楼。",
    "pascals-triangle": "首行 [1]；下一行 [1,1]；第三行中间的 2 由上一行两个 1 相加得到。",
    "house-robber": "选择金额 2、9、1 的三间非相邻房屋，总金额为 12。",
    "perfect-squares": "12 可以写成 4+4+4，只需三个完全平方数。",
    "word-break-ii": "cats and dog 与 cat sand dog 都能逐词连接成原字符串。",
    "longest-increasing-subsequence": "例如 2、3、7、101 保持原相对顺序并严格递增，长度为 4。",
    "maximum-product-subarray": "连续片段 [2,3] 的乘积为 6，大于含 -2 的片段。",
    "palindrome-partitioning": "aab 可以切为 a|a|b，也可切为 aa|b，所有子串均为回文。",
    "longest-valid-parentheses": "中间的 ()() 是长为 4 的连续有效片段。",
    "unique-paths": "3 行 2 列时需两次向下与一次向右，共有 3 种不同排列。",
    "minimum-path-sum": "选择 1→3→1→1→1 这条路径，总和为 7。",
    "longest-common-subsequence": "ace 同时按原顺序出现在 abcde 与 ace 中，长度为 3。",
    "edit-distance": "horse 可先改首字母，再删除 r 与末尾 e，三步得到 ros。",
    "best-time-to-buy-and-sell-stock": "在价格 1 时买入、价格 6 时卖出，单次交易利润为 5。",
    "best-time-to-buy-and-sell-stock-ii": "在 1 买 5 卖盈利 4，再在 3 买 6 卖盈利 3，合计 7。",
    "best-time-to-buy-and-sell-stock-iii": "最多做两次交易，选择低价买入与后续高价卖出可得总利润 6。",
    "jump-game": "可从下标 0 跳到下标 1，再利用该位置的步长到达末尾。",
    "jump-game-ii": "从下标 0 跳到下标 1，然后从下标 1 一次跳到终点，共 2 步。",
    "sort-colors": "0、1、2 三类元素分别归拢后得到 [0,1,1,2,2]。",
    "next-permutation": "[1,3,2] 是所有排列中按字典序紧随 [1,2,3] 的一个。",
    "find-the-duplicate-number": "数组长 5，数字范围为 1 至 4；其中 2 出现了两次。",
    "missing-number": "0 到 3 应有四个数，输入包含 0、1、3，缺少 2。",
    "single-number": "1 与 2 各出现两次，只有 4 出现一次。",
    "partition-labels": "保证每个字母只归属一个片段时，能依次切出长度 9、7、8 的三段。",
    "meeting-rooms-ii": "时刻 5 到 10，长会议 [0,30] 与 [5,10] 同时进行，至少需要两间房。",
    "implement-trie-prefix-tree": "插入 apple 后，完整单词 apple 存在；app 仅是前缀，因此 search 为 False，而 startsWith 为 True。",
    "word-search": "网格中可从 A 向右到 B，再向下到 D，按相邻格子依次拼成 ABD。",
})

for _obsolete in ("word-break-ii", "best-time-to-buy-and-sell-stock-ii",
                  "best-time-to-buy-and-sell-stock-iii", "merge-sorted-array",
                  "missing-number", "meeting-rooms-ii"):
    _GUIDANCE.pop(_obsolete)
    _EXPLANATIONS.pop(_obsolete)

_GUIDANCE.update({
    "n-queens": "传入棋盘边长 n；返回全部有效布局，每个布局是由 n 行组成的字符串列表，顺序不影响本地判定。",
    "top-k-frequent-elements": "传入数字列表 nums 和 k，返回 k 个最常见的不同数值；本地不区分答案中的顺序。",
    "find-median-from-data-stream": "传入操作列表；['addNum', x] 加入数字，['findMedian'] 产生一个浮点数；只返回所有查询结果组成的列表。",
    "kth-largest-element-in-an-array": "传入 nums 与从 1 开始计数的 k；重复值在降序排列中照常占用名次。",
    "majority-element": "传入整数列表，返回出现次数严格过半的元素。",
    "median-of-two-sorted-arrays": "传入两个已排序的数字列表，返回中位数；本地允许返回整数或等值的浮点数。",
})
_EXPLANATIONS.update({
    "n-queens": "4×4 棋盘有两种互不相同的有效摆法，每行、每列与每条斜线都恰好不会出现两个皇后。",
    "top-k-frequent-elements": "1 出现三次、2 出现两次、3 出现一次，所以频率最高的两种数值是 1 和 2。",
    "find-median-from-data-stream": "前两次插入后中间两个数的平均值是 1.5；再加入 3 后中间值为 2。",
    "kth-largest-element-in-an-array": "按降序排列得到 6、5、4、3、2、1，其中第 2 个数字是 5。",
    "majority-element": "2 出现了四次，超过长度 7 的一半，因此它是多数元素。",
    "median-of-two-sorted-arrays": "两组数合并后为 [1,2,3]，正中间的值是 2。",
})


def format_value(value: object) -> str:
    """Use Python literals in examples: None/True/False are valid code."""
    return repr(value)


def _example_input(problem: Problem, args: tuple) -> str:
    names = _PARAMETERS.get(problem.slug)
    if names is None:
        if len(args) != 1:
            names = tuple(f"参数{i + 1}" for i in range(len(args)))
        elif problem.slug in TREE_SLUGS:
            names = ("root",)
        elif isinstance(args[0], str):
            names = ("s",)
        elif isinstance(args[0], int):
            names = ("n",)
        else:
            names = ("nums",)
    return ", ".join(f"{name} = {format_value(value)}" for name, value in zip(names, args))


def description(problem: Problem) -> str:
    cases = CASES[problem.slug]
    lines = [
        "题目描述", STATEMENTS[problem.slug],
        "", "示例",
    ]
    for index, case in enumerate(cases, 1):
        lines.extend((f"", f"示例 {index} · {case.note}", f"输入：{_example_input(problem, case.args)}", f"期望返回：{format_value(case.expected)}"))
        if index == 1 and problem.slug in _EXPLANATIONS:
            lines.append("解释：" + _EXPLANATIONS[problem.slug])
    lines.extend(("", "本地判题接口", "在编辑器中实现 def solve(...)，依次接收示例列出的参数，并直接返回结果。列表和矩阵使用 Python list；下述表示方式只用于本地测试，不等同于 LeetCode 的节点或类接口。"))
    if problem.slug in TREE_SLUGS:
        lines.append("树采用层序列表表示，空节点写 None；若输出是树，仍用层序列表表示。")
    if problem.slug in LIST_SLUGS:
        lines.append("链表采用从头到尾的节点值列表表示；若输出是链表，仍用数值列表表示。")
    lines.append(_GUIDANCE[problem.slug])
    lines.append("本地用例仅校验返回值；引用身份、原地修改和复杂度等要求，请以题目描述为准，不能由这些样例完全验证。")
    return "\n".join(lines)









