"""채널 기반 Pub/Sub (보너스 5).

네트워크 없이 CLI 하나로 동작하므로, 구독자를 이름으로 구분하고
메시지는 구독자별 큐에 쌓아 두었다가 꺼내 본다.
"""
from __future__ import annotations

from .dynamic_array import DynamicArray
from .hash_map import HashMap
from .stack_queue import Queue


class _Subscriber:
    def __init__(self):
        self.channels = HashMap()  # 채널 이름 -> True
        self.inbox = Queue()  # (채널, 메시지)


class PubSub:
    """메시지는 키-값 데이터가 아니므로 used_memory에 포함하지 않는다."""

    def __init__(self):
        self._subscribers = HashMap()  # 구독자 이름 -> _Subscriber
        self._channels = HashMap()  # 채널 이름 -> HashMap(구독자 이름 -> _Subscriber)

    def subscribe(self, name, channel):
        """구독을 등록하고 이 구독자의 구독 채널 수를 돌려준다. 중복 구독은 무시된다."""
        subscriber = self._subscribers.get(name)
        if subscriber is None:
            subscriber = _Subscriber()
            self._subscribers.put(name, subscriber)
        members = self._channels.get(channel)
        if members is None:
            members = HashMap()
            self._channels.put(channel, members)
        members.put(name, subscriber)
        subscriber.channels.put(channel, True)
        return subscriber.channels.size()

    def publish(self, channel, message):
        """채널 구독자의 큐에 메시지를 넣고 받은 구독자 수를 돌려준다.

        구독 전에 발행된 메시지는 보관하지 않는다.
        """
        members = self._channels.get(channel)
        if members is None:
            return 0
        for name in members.keys():
            members.get(name).inbox.enqueue((channel, message))
        return members.size()

    def drain(self, name):
        """구독자의 큐를 도착 순서대로 모두 꺼낸다."""
        messages = DynamicArray()
        subscriber = self._subscribers.get(name)
        if subscriber is not None:
            while len(subscriber.inbox):
                messages.append(subscriber.inbox.dequeue())
        return messages
