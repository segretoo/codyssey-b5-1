"""체이닝 방식 해시맵."""
from __future__ import annotations

from .dynamic_array import DynamicArray
from .linked_list import DoublyLinkedList

_FNV_OFFSET = 0x811C9DC5
_FNV_PRIME = 0x01000193
_MASK_32 = 0xFFFFFFFF


def fnv1a(key):
    """FNV-1a 32비트 해시: 바이트마다 XOR 후 소수를 곱해 비트를 섞는다."""
    value = _FNV_OFFSET
    for byte in key.encode("utf-8", "surrogatepass"):
        value ^= byte
        value = (value * _FNV_PRIME) & _MASK_32
    return value


class _Pair:
    """체인에 저장하는 키-값 한 쌍."""

    __slots__ = ("key", "value")

    def __init__(self, key, value):
        self.key = key
        self.value = value


class HashMap:
    """문자열 키 해시맵. 버킷마다 이중 연결 리스트로 충돌을 처리한다."""

    INITIAL_CAPACITY = 8
    MAX_LOAD_FACTOR = 0.75

    def __init__(self):
        self._capacity = self.INITIAL_CAPACITY
        self._buckets = self._new_buckets(self._capacity)
        self._size = 0

    @staticmethod
    def _new_buckets(capacity):
        buckets = [None] * capacity  # 고정 길이 배열
        for index in range(capacity):
            buckets[index] = DoublyLinkedList()
        return buckets

    @property
    def capacity(self):
        return self._capacity

    def _bucket(self, key):
        return self._buckets[fnv1a(key) % self._capacity]

    def _find_node(self, key):
        """해당 버킷의 체인만 훑어 키가 같은 노드를 찾는다."""
        for node in self._bucket(key):
            if node.data.key == key:
                return node
        return None

    def put(self, key, value):
        """저장하거나 덮어쓴다. 새 키면 True."""
        node = self._find_node(key)
        if node is not None:
            node.data.value = value
            return False
        self._bucket(key).insert_back(_Pair(key, value))
        self._size += 1
        if self._size / self._capacity > self.MAX_LOAD_FACTOR:
            self._resize(self._capacity * 2)
        return True

    def get(self, key, default=None):
        """키의 값을 돌려준다. 없으면 default."""
        node = self._find_node(key)
        return default if node is None else node.data.value

    def remove(self, key):
        """삭제에 성공하면 True."""
        node = self._find_node(key)
        if node is None:
            return False
        self._bucket(key).remove_node(node)
        self._size -= 1
        return True

    def contains(self, key):
        """키 존재 여부."""
        return self._find_node(key) is not None

    def keys(self):
        """전체 키를 DynamicArray로 돌려준다 (순서 보장 없음)."""
        result = DynamicArray()
        for bucket in self._buckets:
            for node in bucket:
                result.append(node.data.key)
        return result

    def size(self):
        """저장된 키 개수. O(1)."""
        return self._size

    def _resize(self, new_capacity):
        """버킷 수가 바뀌면 index = hash % capacity가 달라지므로 전부 다시 배치한다."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = self._new_buckets(new_capacity)
        for bucket in old_buckets:
            for node in bucket:
                self._bucket(node.data.key).insert_back(node.data)
