"""보너스 과제 테스트."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mini_redis.binary_tree import BinaryTree
from mini_redis.bst import BinarySearchTree
from mini_redis.cli import CommandProcessor, tokenize
from mini_redis.dynamic_array import DynamicArray
from mini_redis.stack_queue import Deque, Queue, Stack


class DynamicArrayTest(unittest.TestCase):
    def test_grow_get_set_remove(self):
        array = DynamicArray(2)
        for number in range(5):
            array.append(number)
        self.assertEqual(array.capacity, 8)
        array.set(0, 9)
        self.assertEqual(array.remove(1), 1)
        self.assertEqual(list(array), [9, 2, 3, 4])
        with self.assertRaises(IndexError):
            array.get(4)


class StackQueueDequeTest(unittest.TestCase):
    def test_order(self):
        stack, queue, deque = Stack(), Queue(), Deque()
        for number in (1, 2, 3):
            stack.push(number)
            queue.enqueue(number)
        self.assertEqual([stack.pop() for _ in range(3)], [3, 2, 1])
        self.assertEqual([queue.dequeue() for _ in range(3)], [1, 2, 3])
        deque.push_back(2)
        deque.push_front(1)
        deque.push_back(3)
        self.assertEqual((deque.peek_front(), deque.peek_back()), (1, 3))
        self.assertEqual((deque.pop_back(), deque.pop_front(), deque.pop_front()), (3, 1, 2))
        self.assertIsNone(deque.pop_front())
        self.assertIsNone(stack.pop())
        self.assertIsNone(queue.peek())


class TreeTest(unittest.TestCase):
    def test_traversals(self):
        tree = BinaryTree()
        self.assertEqual(list(tree.postorder()), [])
        for number in range(1, 8):
            tree.insert(number)
        self.assertEqual(list(tree.preorder()), [1, 2, 4, 5, 3, 6, 7])
        self.assertEqual(list(tree.inorder()), [4, 2, 5, 1, 6, 3, 7])
        self.assertEqual(list(tree.postorder()), [4, 5, 2, 6, 7, 3, 1])
        self.assertEqual(list(tree.level_order()), [1, 2, 3, 4, 5, 6, 7])

    def test_bst_random_operations(self):
        tree, expected = BinarySearchTree(), []
        generator = random.Random(7)
        for _ in range(3000):
            value = generator.randint(0, 80)
            present = value in expected
            if generator.random() < 0.55:
                self.assertEqual(tree.insert(value), not present)
                if not present:
                    expected.append(value)
            else:
                self.assertEqual(tree.delete(value), present)
                if present:
                    expected.remove(value)
            self.assertEqual(list(tree.inorder()), sorted(expected))
            self.assertEqual(len(tree), len(expected))
            self.assertEqual(tree.search(value), value in expected)

    def test_skewed_tree_has_no_recursion_limit(self):
        tree = BinarySearchTree()
        for number in range(3000):
            tree.insert(number)
        self.assertEqual(len(tree.postorder()), 3000)


class PubSubTest(unittest.TestCase):
    def setUp(self):
        self.processor = CommandProcessor()

    def check(self, line, expected):
        self.assertEqual(self.processor.execute(tokenize(line)), expected, line)

    def test_channels(self):
        self.check("PUBLISH news early", "(integer) 0")
        self.check("SUBSCRIBE news", '1. "subscribe"\n2. "news"\n3. (integer) 1')
        self.check("SUBSCRIBE news", '1. "subscribe"\n2. "news"\n3. (integer) 1')
        self.check("SUBSCRIBE news bob", '1. "subscribe"\n2. "news"\n3. (integer) 1')
        self.check("SUBSCRIBE game bob", '1. "subscribe"\n2. "game"\n3. (integer) 2')
        self.check('PUBLISH news "hello world"', "(integer) 2")
        self.check("PUBLISH game start", "(integer) 1")
        self.check("MESSAGES bob", '1. "news" "hello world"\n2. "game" "start"')
        self.check("MESSAGES bob", "(empty array)")
        self.check("MESSAGES", '1. "news" "hello world"')
        self.check("MESSAGES nobody", "(empty array)")
        self.check("INFO memory", "used_memory:0\nmaxmemory:0\nevicted_keys:0")

    def test_argument_count(self):
        for line, name in (("SUBSCRIBE", "SUBSCRIBE"), ("PUBLISH news", "PUBLISH"), ("MESSAGES a b", "MESSAGES")):
            self.check(line, f"(error) ERR wrong number of arguments for '{name}' command")


if __name__ == "__main__":
    unittest.main()
