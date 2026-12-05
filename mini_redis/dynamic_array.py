"""고정 길이 배열 위에 만든 동적 배열 (보너스 1)."""
from __future__ import annotations


class DynamicArray:
    """용량이 차면 2배 크기의 새 배열로 옮기는 동적 배열.

    내부 저장소는 길이를 바꾸지 않고 인덱스 접근만 한다.
    """

    def __init__(self, capacity=4):
        self._capacity = max(1, capacity)
        self._slots = [None] * self._capacity
        self._size = 0

    def __len__(self):
        return self._size

    def __iter__(self):
        for index in range(self._size):
            yield self._slots[index]

    @property
    def capacity(self):
        return self._capacity

    def _check(self, index):
        if not 0 <= index < self._size:
            raise IndexError("index out of range")

    def _grow(self):
        """용량을 2배로 늘리고 원소를 옮긴다. O(n)."""
        bigger = [None] * (self._capacity * 2)
        for index in range(self._size):
            bigger[index] = self._slots[index]
        self._slots = bigger
        self._capacity *= 2

    def append(self, item):
        """끝에 추가한다. 분할 상환 O(1)."""
        if self._size == self._capacity:
            self._grow()
        self._slots[self._size] = item
        self._size += 1

    def get(self, index):
        """index 위치의 원소. O(1)."""
        self._check(index)
        return self._slots[index]

    def set(self, index, item):
        """index 위치의 원소를 교체한다. O(1)."""
        self._check(index)
        self._slots[index] = item

    def remove(self, index):
        """index 위치를 제거하고 뒤 원소를 한 칸씩 당긴다. O(n), 맨 끝은 O(1)."""
        self._check(index)
        item = self._slots[index]
        for position in range(index, self._size - 1):
            self._slots[position] = self._slots[position + 1]
        self._size -= 1
        self._slots[self._size] = None
        return item
