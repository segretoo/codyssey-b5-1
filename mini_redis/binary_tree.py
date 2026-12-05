"""이진 트리와 4가지 순회 (보너스 3).

재귀 대신 직접 만든 스택·큐를 써서, 트리가 깊어져도 재귀 한도에 걸리지 않는다.
"""
from __future__ import annotations

from .dynamic_array import DynamicArray
from .stack_queue import Queue, Stack


class TreeNode:
    __slots__ = ("value", "left", "right")

    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BinaryTree:
    """위에서 아래, 왼쪽에서 오른쪽 순서로 채우는 이진 트리(완전 이진 트리)."""

    def __init__(self):
        self.root = None
        self._size = 0

    def __len__(self):
        return self._size

    def insert(self, value):
        """레벨 순서상 첫 번째 빈 자리에 넣는다. O(n)."""
        node = TreeNode(value)
        self._size += 1
        if self.root is None:
            self.root = node
            return
        waiting = Queue()
        waiting.enqueue(self.root)
        while True:
            current = waiting.dequeue()
            if current.left is None:
                current.left = node
                return
            if current.right is None:
                current.right = node
                return
            waiting.enqueue(current.left)
            waiting.enqueue(current.right)

    def preorder(self):
        """전위: 부모 → 왼쪽 → 오른쪽."""
        result, pending = DynamicArray(), Stack()
        if self.root is not None:
            pending.push(self.root)
        while len(pending):
            node = pending.pop()
            result.append(node.value)
            if node.right is not None:
                pending.push(node.right)  # 먼저 넣은 것이 나중에 나온다
            if node.left is not None:
                pending.push(node.left)
        return result

    def inorder(self):
        """중위: 왼쪽 → 부모 → 오른쪽."""
        result, pending = DynamicArray(), Stack()
        node = self.root
        while node is not None or len(pending):
            while node is not None:
                pending.push(node)
                node = node.left
            node = pending.pop()
            result.append(node.value)
            node = node.right
        return result

    def postorder(self):
        """후위: 왼쪽 → 오른쪽 → 부모. (부모→오른쪽→왼쪽)을 뒤집어 얻는다."""
        pending, reversed_order = Stack(), Stack()
        if self.root is not None:
            pending.push(self.root)
        while len(pending):
            node = pending.pop()
            reversed_order.push(node.value)
            if node.left is not None:
                pending.push(node.left)
            if node.right is not None:
                pending.push(node.right)
        result = DynamicArray()
        while len(reversed_order):
            result.append(reversed_order.pop())
        return result

    def level_order(self):
        """레벨: 위층부터 왼쪽에서 오른쪽으로."""
        result, waiting = DynamicArray(), Queue()
        if self.root is not None:
            waiting.enqueue(self.root)
        while len(waiting):
            node = waiting.dequeue()
            result.append(node.value)
            if node.left is not None:
                waiting.enqueue(node.left)
            if node.right is not None:
                waiting.enqueue(node.right)
        return result
