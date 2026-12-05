"""REPL: 입력 파싱, 명령 실행, Redis 스타일 출력."""
from __future__ import annotations

from .dynamic_array import DynamicArray
from .hash_map import HashMap
from .pubsub import PubSub
from .store import MiniRedisStore, OutOfMemoryError

PROMPT = "mini-redis> "
INT64_MAX = 2**63 - 1

ERR_NOT_INTEGER = "(error) ERR value is not an integer or out of range"
ERR_OOM = "(error) OOM command not allowed when used_memory > 'maxmemory'"
ERR_QUOTES = "(error) ERR unbalanced quotes in request"
ERR_SYNTAX = "(error) ERR syntax error"
DEFAULT_SUBSCRIBER = "default"


class ParseError(Exception):
    """따옴표가 맞지 않는 입력."""


def tokenize(line):
    """공백으로 나누되 큰따옴표 안은 하나의 토큰으로 본다. \\" 와 \\\\ 지원."""
    tokens = DynamicArray()
    index, length = 0, len(line)
    while index < length:
        if line[index].isspace():
            index += 1
            continue
        if line[index] != '"':
            start = index
            while index < length and not line[index].isspace():
                index += 1
            tokens.append(line[start:index])
            continue

        index += 1
        text = ""
        while index < length and line[index] != '"':
            if line[index] == "\\" and index + 1 < length and line[index + 1] in '"\\':
                index += 1
            text += line[index]
            index += 1
        if index >= length or (index + 1 < length and not line[index + 1].isspace()):
            raise ParseError()
        index += 1
        tokens.append(text)
    return tokens


def parse_int(text):
    """부호 있는 64비트 정수만 허용한다. 실패하면 None."""
    digits = text[1:] if text.startswith("-") else text
    if not digits or len(digits) > 19 or any(char not in "0123456789" for char in digits):
        return None
    number = int(text)
    return number if -INT64_MAX - 1 <= number <= INT64_MAX else None


def quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def integer(number):
    return f"(integer) {int(number)}"


class CommandProcessor:
    """토큰 목록을 받아 출력 문자열을 만든다."""

    def __init__(self, store=None):
        self.store = store if store is not None else MiniRedisStore()
        self.pubsub = PubSub()
        # 명령 테이블도 직접 만든 해시맵 사용: 이름 -> (최소 토큰 수, 최대 토큰 수, 처리 함수)
        self._commands = HashMap()
        self._register("SET", 3, self._set)
        self._register("GET", 2, self._get)
        self._register("DEL", 2, self._del)
        self._register("EXISTS", 2, self._exists)
        self._register("DBSIZE", 1, self._dbsize)
        self._register("KEYS", 1, self._keys)
        self._register("CONFIG", 4, self._config)
        self._register("INFO", 2, self._info)
        self._register("EXPIRE", 3, self._expire)
        self._register("TTL", 2, self._ttl)
        self._register("SUBSCRIBE", 2, self._subscribe, most=3)
        self._register("PUBLISH", 3, self._publish)
        self._register("MESSAGES", 1, self._messages, most=2)

    def _register(self, name, least, handler, most=None):
        self._commands.put(name, (least, least if most is None else most, handler))

    def execute(self, tokens):
        """명령 이름과 인자 개수를 확인한 뒤 처리 함수를 호출한다."""
        raw_name = tokens.get(0)
        name = raw_name.upper()
        command = self._commands.get(name)
        if command is None:
            return f"(error) ERR unknown command '{raw_name}'"
        least, most, handler = command
        if not least <= len(tokens) <= most:
            return f"(error) ERR wrong number of arguments for '{name}' command"
        return handler(tokens)

    def _set(self, args):
        try:
            self.store.set(args.get(1), args.get(2))
        except OutOfMemoryError:
            return ERR_OOM
        return "OK"

    def _get(self, args):
        value = self.store.get(args.get(1))
        return "(nil)" if value is None else quote(value)

    def _del(self, args):
        return integer(self.store.delete(args.get(1)))

    def _exists(self, args):
        return integer(self.store.exists(args.get(1)))

    def _dbsize(self, args):
        return integer(self.store.dbsize())

    def _keys(self, args):
        keys = self.store.keys()
        if len(keys) == 0:
            return "(empty array)"
        return "\n".join(f"{number}. {quote(key)}" for number, key in enumerate(keys, 1))

    def _config(self, args):
        if args.get(1).upper() != "SET" or args.get(2).lower() != "maxmemory":
            return ERR_SYNTAX
        limit = parse_int(args.get(3))
        if limit is None or limit < 0:
            return ERR_NOT_INTEGER
        self.store.set_maxmemory(limit)
        return "OK"

    def _info(self, args):
        if args.get(1).lower() != "memory":
            return ERR_SYNTAX
        used, limit, evicted = self.store.memory_info()
        return f"used_memory:{used}\nmaxmemory:{limit}\nevicted_keys:{evicted}"

    def _expire(self, args):
        seconds = parse_int(args.get(2))
        if seconds is None:
            return ERR_NOT_INTEGER
        return integer(self.store.expire(args.get(1), seconds))

    def _ttl(self, args):
        return integer(self.store.ttl(args.get(1)))

    # ---- Pub/Sub ----
    def _subscribe(self, args):
        channel = args.get(1)
        name = args.get(2) if len(args) == 3 else DEFAULT_SUBSCRIBER
        count = self.pubsub.subscribe(name, channel)
        return f'1. "subscribe"\n2. {quote(channel)}\n3. {integer(count)}'

    def _publish(self, args):
        return integer(self.pubsub.publish(args.get(1), args.get(2)))

    def _messages(self, args):
        name = args.get(1) if len(args) == 2 else DEFAULT_SUBSCRIBER
        messages = self.pubsub.drain(name)
        if len(messages) == 0:
            return "(empty array)"
        return "\n".join(
            f"{number}. {quote(channel)} {quote(text)}"
            for number, (channel, text) in enumerate(messages, 1)
        )


def run(processor=None):
    """exit / quit / EOF / Ctrl+C 까지 명령을 반복 처리한다."""
    processor = processor or CommandProcessor()
    while True:
        try:
            line = input(PROMPT)
            tokens = tokenize(line)
        except (EOFError, KeyboardInterrupt):
            print()
            return
        except ParseError:
            print(ERR_QUOTES)
            continue
        except UnicodeDecodeError:
            print("(error) ERR invalid utf-8 input")
            continue
        if len(tokens) == 0:
            continue
        if len(tokens) == 1 and tokens.get(0).lower() in ("exit", "quit"):
            return
        print(processor.execute(tokens))
