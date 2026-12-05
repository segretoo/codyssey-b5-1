"""이진 탐색 트리 (보너스 4). 왼쪽 < 부모 < 오른쪽."""
from __future__ import annotations

from .binary_tree import BinaryTree, TreeNode


class BinarySearchTree(BinaryTree):
    """삽입·탐색·삭제가 O(h). h는 트리 높이로, 균형이면 log n, 최악은 n.

    inorder() 결과는 항상 오름차순이다.
    """

    def _locate(self, value):
        """(부모, 노드)를 돌려준다. 없으면 노드는 None."""
        parent, node = None, self.root
        while node is not None and node.value != value:
            parent = node
            node = node.left if value < node.value else node.right
        return parent, node

    def insert(self, value):
        """새 값이면 True, 중복이면 False."""
        parent, node = self._locate(value)
        if node is not None:
            return False
        if parent is None:
            self.root = TreeNode(value)
        elif value < parent.value:
            parent.left = TreeNode(value)
        else:
            parent.right = TreeNode(value)
        self._size += 1
        return True

    def search(self, value):
        return self._locate(value)[1] is not None

    def delete(self, value):
        """삭제했으면 True. 자식이 둘이면 중위 후속자 값으로 대체한다."""
        parent, node = self._locate(value)
        if node is None:
            return False
        if node.left is not None and node.right is not None:
            successor_parent, successor = node, node.right
            while successor.left is not None:
                successor_parent, successor = successor, successor.left
            node.value = successor.value
            parent, node = successor_parent, successor  # 이제 후속자를 제거
        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        self._size -= 1
        return True
