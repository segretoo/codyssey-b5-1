"""이중 연결 리스트. LRU 순서 추적과 해시맵 체이닝에 함께 쓴다."""
from __future__ import annotations


class Node:
    """prev, next, data 필드를 가진 노드."""

    __slots__ = ("prev", "next", "data")

    def __init__(self, data=None):
        self.prev = None
        self.next = None
        self.data = data


class DoublyLinkedList:
    """양 끝에 빈 노드(sentinel)를 둔 이중 연결 리스트.

    sentinel 덕분에 '맨 앞/맨 뒤/비어 있음' 예외 분기 없이
    모든 삽입·삭제·이동이 포인터 몇 개 교체(O(1))로 끝난다.
    """

    def __init__(self):
        self._head = Node()
        self._tail = Node()
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size = 0

    def __len__(self):
        return self._size

    def __iter__(self):
        """앞에서 뒤로 노드를 순회한다."""
        node = self._head.next
        while node is not self._tail:
            following = node.next  # 순회 중 현재 노드를 지워도 안전하게
            yield node
            node = following

    def _link_after(self, anchor, node):
        node.prev = anchor
        node.next = anchor.next
        anchor.next.prev = node
        anchor.next = node
        self._size += 1

    def insert_front(self, data):
        """맨 앞에 삽입하고 생성한 노드를 돌려준다."""
        node = Node(data)
        self._link_after(self._head, node)
        return node

    def insert_back(self, data):
        """맨 뒤에 삽입하고 생성한 노드를 돌려준다."""
        node = Node(data)
        self._link_after(self._tail.prev, node)
        return node

    def remove_node(self, node):
        """주어진 노드를 떼어내고 data를 돌려준다."""
        if node.prev is None or node.next is None:
            raise ValueError("node is not linked")
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None
        self._size -= 1
        return node.data

    def remove_front(self):
        """맨 앞 data를 제거해 돌려준다. 비어 있으면 None."""
        if self._size == 0:
            return None
        return self.remove_node(self._head.next)

    def remove_back(self):
        """맨 뒤 data를 제거해 돌려준다. 비어 있으면 None."""
        if self._size == 0:
            return None
        return self.remove_node(self._tail.prev)

    def move_to_front(self, node):
        """이미 연결된 노드를 맨 앞으로 옮긴다. 노드 객체는 그대로 유지된다."""
        if self._head.next is node:
            return
        self.remove_node(node)
        self._link_after(self._head, node)

    def peek_front(self):
        """맨 앞 노드를 제거하지 않고 돌려준다. 비어 있으면 None."""
        return None if self._size == 0 else self._head.next

    def peek_back(self):
        """맨 뒤 노드를 제거하지 않고 돌려준다. 비어 있으면 None."""
        return None if self._size == 0 else self._tail.prev
