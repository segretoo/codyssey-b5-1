"""이중 연결 리스트를 재사용한 스택·큐·덱 (보너스 2)."""
from __future__ import annotations

from .linked_list import DoublyLinkedList


class Deque:
    """양쪽 끝에서 넣고 빼는 자료구조. 모든 연산 O(1)."""

    def __init__(self):
        self._items = DoublyLinkedList()

    def __len__(self):
        return len(self._items)

    def push_front(self, item):
        self._items.insert_front(item)

    def push_back(self, item):
        self._items.insert_back(item)

    def pop_front(self):
        """비어 있으면 None."""
        return self._items.remove_front()

    def pop_back(self):
        """비어 있으면 None."""
        return self._items.remove_back()

    def peek_front(self):
        node = self._items.peek_front()
        return None if node is None else node.data

    def peek_back(self):
        node = self._items.peek_back()
        return None if node is None else node.data


class Stack:
    """후입선출(LIFO). 덱의 뒤쪽만 사용한다."""

    def __init__(self):
        self._items = Deque()

    def __len__(self):
        return len(self._items)

    def push(self, item):
        self._items.push_back(item)

    def pop(self):
        return self._items.pop_back()

    def peek(self):
        return self._items.peek_back()


class Queue:
    """선입선출(FIFO). 뒤로 넣고 앞에서 꺼낸다."""

    def __init__(self):
        self._items = Deque()

    def __len__(self):
        return len(self._items)

    def enqueue(self, item):
        self._items.push_back(item)

    def dequeue(self):
        return self._items.pop_front()

    def peek(self):
        return self._items.peek_front()
