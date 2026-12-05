"""배열 기반 최소 힙. TTL 만료 시각 관리에 쓴다."""
from __future__ import annotations

from .dynamic_array import DynamicArray


class MinHeap:
    """완전 이진 트리를 배열로 표현한 최소 힙.

    부모 = (i - 1) // 2, 자식 = 2i + 1, 2i + 2
    요소는 (expire_at, key) 튜플이며 가장 이른 만료가 루트에 온다.
    """

    def __init__(self):
        self._items = DynamicArray()

    def size(self):
        """요소 개수."""
        return len(self._items)

    def peek(self):
        """최솟값을 제거하지 않고 돌려준다. 비어 있으면 None. O(1)."""
        return self._items.get(0) if self.size() else None

    def push(self, item):
        """O(log n)."""
        self._items.append(item)
        self._heapify_up(self.size() - 1)

    def pop(self):
        """최솟값을 꺼낸다. 비어 있으면 None. O(log n)."""
        if self.size() == 0:
            return None
        smallest = self._items.get(0)
        last = self._items.remove(self.size() - 1)
        if self.size():
            self._items.set(0, last)
            self._heapify_down(0)
        return smallest

    def _swap(self, first, second):
        held = self._items.get(first)
        self._items.set(first, self._items.get(second))
        self._items.set(second, held)

    def _heapify_up(self, index):
        """부모보다 작은 동안 위로 올린다."""
        while index > 0:
            parent = (index - 1) // 2
            if self._items.get(index) >= self._items.get(parent):
                break
            self._swap(index, parent)
            index = parent

    def _heapify_down(self, index):
        """두 자식 중 더 작은 쪽보다 큰 동안 아래로 내린다."""
        while True:
            smallest = index
            for child in (2 * index + 1, 2 * index + 2):
                if child < self.size() and self._items.get(child) < self._items.get(smallest):
                    smallest = child
            if smallest == index:
                return
            self._swap(index, smallest)
            index = smallest
