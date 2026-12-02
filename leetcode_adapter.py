"""Code injected into the isolated judge process for LeetCode Python 3 signatures.

User code can still expose solve(*args). Official class templates may instead use
Solution, MedianFinder, LRUCache, MinStack or Trie. Inputs are transformed from
this app's JSON-style local examples to nodes before calling class methods.
"""

CHILD_ADAPTER = '''from collections import deque
from typing import *

class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

class Node:
    def __init__(self, x=0, next=None, random=None):
        self.val, self.next, self.random = x, next, random

def make_list(values):
    dummy = ListNode()
    tail = dummy
    for val in values:
        tail.next = ListNode(val)
        tail = tail.next
    return dummy.next

def list_values(node):
    values, visited = [], set()
    while node is not None:
        if id(node) in visited or len(values) > 10000:
            raise ValueError('返回的链表存在环或过长')
        visited.add(id(node))
        values.append(node.val)
        node = node.next
    return values

def make_tree(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    q = deque([root])
    index = 1
    while q and index < len(values):
        node = q.popleft()
        for direction in ('left', 'right'):
            if index < len(values) and values[index] is not None:
                child = TreeNode(values[index])
                setattr(node, direction, child)
                q.append(child)
            index += 1
    return root

def tree_values(root):
    if root is None:
        return []
    result, q, seen = [], deque([root]), set()
    while q:
        node = q.popleft()
        if node is None:
            result.append(None)
            continue
        if id(node) in seen or len(result) > 10000:
            raise ValueError('返回的树存在环或过长')
        seen.add(id(node))
        result.append(node.val)
        q.extend((node.left, node.right))
    while result and result[-1] is None:
        result.pop()
    return result

def find_node(root, value):
    if root is None:
        return None
    if root.val == value:
        return root
    return find_node(root.left, value) or find_node(root.right, value)

def make_random_list(values):
    nodes = [Node(item[0]) for item in values]
    for i, item in enumerate(values):
        nodes[i].next = nodes[i+1] if i+1 < len(nodes) else None
        nodes[i].random = nodes[item[1]] if item[1] is not None else None
    return nodes[0] if nodes else None

def random_values(head):
    nodes, seen = [], set()
    while head is not None:
        if id(head) in seen or len(nodes) > 10000:
            raise ValueError('随机链表存在环')
        seen.add(id(head))
        nodes.append(head)
        head = head.next
    positions = {id(node): i for i, node in enumerate(nodes)}
    return [[node.val, positions[id(node.random)] if node.random is not None else None] for node in nodes]

LIST_FIRST = {'reverse-linked-list', 'palindrome-linked-list', 'merge-two-sorted-lists',
              'add-two-numbers', 'remove-nth-node-from-end-of-list',
              'swap-nodes-in-pairs', 'reverse-nodes-in-k-group', 'sort-list'}
TREE_FIRST = {'binary-tree-inorder-traversal', 'maximum-depth-of-binary-tree',
              'invert-binary-tree', 'symmetric-tree', 'diameter-of-binary-tree',
              'binary-tree-level-order-traversal', 'validate-binary-search-tree',
              'kth-smallest-element-in-a-bst', 'binary-tree-right-side-view',
              'flatten-binary-tree-to-linked-list', 'path-sum-iii',
              'lowest-common-ancestor-of-a-binary-tree', 'binary-tree-maximum-path-sum'}
TREE_OUTPUT = {'invert-binary-tree', 'convert-sorted-array-to-binary-search-tree',
               'construct-binary-tree-from-preorder-and-inorder-traversal'}
LIST_OUTPUT = {'reverse-linked-list', 'merge-two-sorted-lists', 'add-two-numbers',
               'remove-nth-node-from-end-of-list', 'swap-nodes-in-pairs',
               'reverse-nodes-in-k-group', 'sort-list', 'merge-k-sorted-lists'}
IN_PLACE_TREES = {'flatten-binary-tree-to-linked-list'}

def invoke(namespace, args, slug):
    if callable(namespace.get('solve')):
        result = namespace['solve'](*args)
        return args[0] if result is None and slug in {'move-zeroes','rotate-array','set-matrix-zeroes','rotate-image','sort-colors','next-permutation'} else result
    design = {'lru-cache': 'LRUCache', 'min-stack': 'MinStack',
              'implement-trie-prefix-tree': 'Trie',
              'find-median-from-data-stream': 'MedianFinder'}
    if slug in design:
        cls = namespace.get(design[slug])
        if cls is None:
            raise NameError('请实现 '+design[slug]+' 类')
        instance = cls(args[0]) if slug == 'lru-cache' else cls()
        ops = args[1] if slug == 'lru-cache' else args[0]
        outputs = []
        for op in ops:
            result = getattr(instance, op[0])(*op[1:])
            if op[0] in {'get','top','getMin','search','startsWith','findMedian'}:
                outputs.append(result)
        return outputs
    cls = namespace.get('Solution')
    if cls is None:
        raise NameError('请定义 LeetCode 的 Solution 类（或 solve 函数）')
    preferred = namespace.get('__entry_method__')
    method = preferred if preferred and callable(getattr(cls, preferred, None)) else next(
        (key for key, value in cls.__dict__.items()
         if not key.startswith('_') and callable(value)), None)
    if method is None:
        raise NameError('Solution 类中没有可调用的方法')
    obj = cls()
    if slug == 'intersection-of-two-linked-lists':
        left, right, tail = args
        shared = make_list(tail)
        a, b = make_list(left), make_list(right)
        def append(head):
            if head is None:
                return shared
            node = head
            while node.next is not None:
                node = node.next
            node.next = shared
            return head
        found = getattr(obj, method)(append(a), append(b))
        return found.val if found else None
    if slug in {'linked-list-cycle', 'linked-list-cycle-ii'}:
        values, pos = args
        nodes = [ListNode(v) for v in values]
        for i in range(len(nodes)-1):
            nodes[i].next = nodes[i+1]
        if nodes and pos >= 0:
            nodes[-1].next = nodes[pos]
        found = getattr(obj, method)(nodes[0] if nodes else None)
        return bool(found) if slug == 'linked-list-cycle' else nodes.index(found) if found in nodes else -1
    if slug == 'copy-list-with-random-pointer':
        return random_values(getattr(obj, method)(make_random_list(args[0])))
    if slug in LIST_FIRST:
        args[0] = make_list(args[0])
        if slug in {'merge-two-sorted-lists', 'add-two-numbers'}:
            args[1] = make_list(args[1])
    elif slug == 'merge-k-sorted-lists':
        args[0] = [make_list(row) for row in args[0]]
    elif slug in TREE_FIRST:
        args[0] = make_tree(args[0])
    elif slug == 'number-of-islands':
        args[0] = [list(row) for row in args[0]]
    if slug == 'lowest-common-ancestor-of-a-binary-tree':
        args[1], args[2] = find_node(args[0], args[1]), find_node(args[0], args[2])
    original_root = args[0] if slug in IN_PLACE_TREES else None
    result = getattr(obj, method)(*args)
    if slug in LIST_OUTPUT:
        return list_values(result)
    if slug == 'copy-list-with-random-pointer':
        return random_values(result)
    if slug == 'lowest-common-ancestor-of-a-binary-tree':
        return result.val if result else None
    if slug in IN_PLACE_TREES:
        values, visited, node = [], set(), original_root
        while node is not None:
            if node.left is not None or id(node) in visited:
                raise ValueError('左子树未清空或链表出现环')
            visited.add(id(node))
            values.append(node.val)
            node = node.right
        return values
    if slug in TREE_OUTPUT:
        return tree_values(result)
    if result is None and slug in {'move-zeroes','rotate-array','set-matrix-zeroes','rotate-image','sort-colors','next-permutation'}:
        return args[0]
    return result
'''

