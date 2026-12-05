"""python3 -m unittest discover -s tests -v"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mini_redis.cli import CommandProcessor, tokenize
from mini_redis.hash_map import HashMap
from mini_redis.linked_list import DoublyLinkedList
from mini_redis.min_heap import MinHeap
from mini_redis.store import MiniRedisStore


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


class StructureTest(unittest.TestCase):
    def test_linked_list_order(self):
        items = DoublyLinkedList()
        first = items.insert_back("a")
        items.insert_back("b")
        items.insert_front("z")
        items.move_to_front(first)
        self.assertEqual([node.data for node in items], ["a", "z", "b"])
        self.assertEqual(items.remove_front(), "a")
        self.assertEqual(items.remove_back(), "b")
        self.assertEqual(len(items), 1)

    def test_hash_map_resize_keeps_entries(self):
        table = HashMap()
        for number in range(6):
            table.put(f"k{number}", number)
        self.assertEqual(table.capacity, 8)  # 6/8 = 0.75 는 초과가 아님
        for number in range(6, 500):
            table.put(f"k{number}", number)
        self.assertEqual(table.size(), 500)
        self.assertLessEqual(table.size() / table.capacity, 0.75)
        for number in range(500):
            self.assertEqual(table.get(f"k{number}"), number)
        self.assertTrue(table.remove("k7"))
        self.assertFalse(table.contains("k7"))
        self.assertEqual(len(table.keys()), 499)

    def test_heap_pops_in_order(self):
        heap = MinHeap()
        values = [random.randint(0, 99) for _ in range(300)]
        for value in values:
            heap.push((value, "k"))
        self.assertEqual([heap.pop()[0] for _ in values], sorted(values))
        self.assertIsNone(heap.pop())


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.processor = CommandProcessor(MiniRedisStore(self.clock))

    def run_line(self, line):
        return self.processor.execute(tokenize(line))

    def check(self, line, expected):
        self.assertEqual(self.run_line(line), expected, line)

    def test_basic_commands(self):
        self.check("KEYS", "(empty array)")
        self.check('SET name "Kim Moon"', "OK")
        self.check("GET name", '"Kim Moon"')
        self.check("EXISTS name", "(integer) 1")
        self.check("DBSIZE", "(integer) 1")
        self.check("KEYS", '1. "name"')
        self.check("DEL name", "(integer) 1")
        self.check("DEL name", "(integer) 0")
        self.check("GET name", "(nil)")

    def test_spec_example(self):
        self.check("CONFIG SET maxmemory 30", "OK")
        self.check('SET user:1 "Alice"', "OK")
        self.check('SET user:2 "Bob"', "OK")
        self.check('SET user:3 "Charlie"', "OK")
        self.check("GET user:1", "(nil)")
        self.check("INFO memory", "used_memory:22\nmaxmemory:30\nevicted_keys:1")
        self.check("EXPIRE user:2 3", "(integer) 1")
        self.clock.now += 0.5
        self.check("TTL user:2", "(integer) 2")
        self.clock.now += 3
        self.check("GET user:2", "(nil)")
        self.check("TTL user:2", "(integer) -2")
        self.check("INFO memory", "used_memory:13\nmaxmemory:30\nevicted_keys:1")

    def test_get_protects_from_eviction(self):
        self.check("CONFIG SET maxmemory 4", "OK")
        self.check("SET a 1", "OK")
        self.check("SET b 2", "OK")
        self.check("GET a", '"1"')
        self.check("SET c 3", "OK")
        self.check("EXISTS a", "(integer) 1")
        self.check("EXISTS b", "(integer) 0")

    def test_oom_keeps_old_value(self):
        self.check("CONFIG SET maxmemory 5", "OK")
        self.check("SET a 1", "OK")
        self.check("SET a 123456", "(error) OOM command not allowed when used_memory > 'maxmemory'")
        self.check("GET a", '"1"')
        self.check("INFO memory", "used_memory:2\nmaxmemory:5\nevicted_keys:0")

    def test_utf8_memory(self):
        self.check("SET 키 값", "OK")
        self.check("INFO memory", "used_memory:6\nmaxmemory:0\nevicted_keys:0")

    def test_ttl_rules(self):
        self.check("EXPIRE none 5", "(integer) 0")
        self.check("TTL none", "(integer) -2")
        self.check("SET a 1", "OK")
        self.check("TTL a", "(integer) -1")
        self.check("EXPIRE a 10", "(integer) 1")
        self.check("SET a 2", "OK")  # TTL 초기화
        self.clock.now += 20
        self.check("GET a", '"2"')
        self.check("EXPIRE a 5", "(integer) 1")
        self.check("EXPIRE a 50", "(integer) 1")  # 재설정
        self.clock.now += 10
        self.check("EXISTS a", "(integer) 1")
        self.check("EXPIRE a 0", "(integer) 1")
        self.check("DBSIZE", "(integer) 0")

    def test_deleted_key_ignores_old_expiration(self):
        self.check("SET a 1", "OK")
        self.check("EXPIRE a 5", "(integer) 1")
        self.check("DEL a", "(integer) 1")
        self.check("SET a 2", "OK")
        self.clock.now += 10
        self.check("GET a", '"2"')

    def test_errors(self):
        self.check("HELLO", "(error) ERR unknown command 'HELLO'")
        self.check("GET", "(error) ERR wrong number of arguments for 'GET' command")
        bad_integer = "(error) ERR value is not an integer or out of range"
        self.check("CONFIG SET maxmemory abc", bad_integer)
        self.check("CONFIG SET maxmemory -1", bad_integer)
        self.check("EXPIRE a 1.5", bad_integer)
        self.check("EXPIRE a 99999999999999999999", bad_integer)


if __name__ == "__main__":
    unittest.main()
