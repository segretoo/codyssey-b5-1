"""저장소 로직: 해시맵 + LRU 리스트 + TTL 힙을 하나로 묶는다."""
from __future__ import annotations

import time

from .hash_map import HashMap
from .linked_list import DoublyLinkedList
from .min_heap import MinHeap


class OutOfMemoryError(Exception):
    """단일 엔트리가 maxmemory보다 커서 저장할 수 없을 때."""


def entry_size(key, value):
    """used_memory 공식: len(utf8(key)) + len(utf8(value))."""
    return len(key.encode("utf-8", "surrogatepass")) + len(value.encode("utf-8", "surrogatepass"))


class _Entry:
    """해시맵의 value: 저장 값, LRU 노드, 만료 시각."""
    __slots__ = ("value", "lru_node", "expire_at")

    def __init__(self, value, lru_node):
        self.value = value
        self.lru_node = lru_node  # LRU 리스트 안의 자기 위치 (O(1) 이동용)
        self.expire_at = None


class MiniRedisStore:
    """String 타입 Key-Value 저장소. 출력 형식은 모른다."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock  # 시스템 시각 변경에 영향받지 않는 단조 시계
        self._data = HashMap()
        self._lru = DoublyLinkedList()  # 앞: 최근 사용, 뒤: 가장 오래됨
        self._expirations = MinHeap()
        self.used_memory = 0
        self.maxmemory = 0  # 0 = 무제한
        self.evicted_keys = 0

    # ---- String 명령 ----
    def set(self, key, value):
        """저장 후 LRU를 갱신하고, 제한을 넘으면 오래된 키를 제거한다. TTL은 초기화."""
        self._purge_expired()
        new_size = entry_size(key, value)
        if self.maxmemory > 0 and new_size > self.maxmemory:
            raise OutOfMemoryError()

        entry = self._data.get(key)
        if entry is None:
            self._data.put(key, _Entry(value, self._lru.insert_front(key)))
            self.used_memory += new_size
        else:
            self.used_memory += new_size - entry_size(key, entry.value)
            entry.value = value
            entry.expire_at = None  # 덮어쓰면 TTL 초기화
            self._lru.move_to_front(entry.lru_node)
        self._evict_if_needed()

    def get(self, key):
        """값을 돌려준다. 없거나 만료됐으면 None (LRU 갱신 없음)."""
        entry = self._find(key)
        if entry is None:
            return None
        self._lru.move_to_front(entry.lru_node)
        return entry.value

    def delete(self, key):
        """삭제했으면 True, 키가 없으면 False."""
        entry = self._find(key)
        if entry is None:
            return False
        self._remove(key, entry)
        return True

    def exists(self, key):
        """존재 여부만 확인한다 (LRU 갱신 없음)."""
        return self._find(key) is not None

    def dbsize(self):
        """만료 키를 정리한 뒤의 키 개수."""
        self._purge_expired()
        return self._data.size()

    def keys(self):
        """만료 키를 정리한 뒤의 전체 키 (DynamicArray)."""
        self._purge_expired()
        return self._data.keys()

    # ---- 메모리 ----
    def set_maxmemory(self, limit):
        """제한만 바꾼다. LRU 제거는 명세대로 다음 SET 이후에 수행한다."""
        self.maxmemory = limit

    def memory_info(self):
        """(used_memory, maxmemory, evicted_keys)"""
        self._purge_expired()
        return self.used_memory, self.maxmemory, self.evicted_keys

    # ---- TTL ----
    def expire(self, key, seconds):
        """성공 1, 키 없음 0. seconds <= 0 이면 즉시 삭제."""
        entry = self._find(key)
        if entry is None:
            return 0
        if seconds <= 0:
            self._remove(key, entry)
            return 1
        entry.expire_at = self._clock() + seconds
        self._expirations.push((entry.expire_at, key))
        return 1

    def ttl(self, key):
        """키 없음 -2, 만료 없음 -1, 그 외 남은 초(내림)."""
        entry = self._find(key)
        if entry is None:
            return -2
        if entry.expire_at is None:
            return -1
        return max(0, int(entry.expire_at - self._clock()))

    # ---- 내부 ----
    def _find(self, key):
        """만료 정리를 먼저 한 뒤 조회한다."""
        self._purge_expired()
        return self._data.get(key)

    def _remove(self, key, entry):
        """데이터·LRU·메모리 사용량에서 함께 제거한다.

        힙의 항목은 그대로 두고, 꺼낼 때 유효성을 확인한다(lazy deletion).
        """
        self._lru.remove_node(entry.lru_node)
        self._data.remove(key)
        self.used_memory -= entry_size(key, entry.value)

    def _purge_expired(self):
        """힙 루트가 만료 시각을 지난 동안만 꺼낸다."""
        now = self._clock()
        while self._expirations.size() and self._expirations.peek()[0] <= now:
            expire_at, key = self._expirations.pop()
            entry = self._data.get(key)
            # 삭제·덮어쓰기·재설정된 키의 옛 항목은 expire_at이 달라 무시된다.
            if entry is not None and entry.expire_at == expire_at:
                self._remove(key, entry)

    def _evict_if_needed(self):
        """used_memory가 maxmemory 이하가 될 때까지 LRU 맨 뒤 키를 제거한다."""
        while self.maxmemory > 0 and self.used_memory > self.maxmemory:
            key = self._lru.peek_back().data
            self._remove(key, self._data.get(key))
            self.evicted_keys += 1
