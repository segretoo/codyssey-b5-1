<div align="center">

# ⚡ Mini Redis

### 해시맵 · 이중 연결 리스트 · 최소 힙을 직접 구현한 CLI In-Memory Key-Value 저장소

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![Dependencies](https://img.shields.io/badge/외부_라이브러리-없음-brightgreen)

</div>

> 내장 `dict`에 맡기던 일을 직접 만들어 보면서, Redis가 빠른 이유를 코드로 설명하는 것이 목표입니다.

**미션**: B5-1 · 정보를 엄청 빠르게 찾아주는 작은 저장소 만들기

## 프로젝트 개요
Redis의 String 명령어, 메모리 제한(LRU 제거), 만료 시간(TTL)을 터미널에서 동작하도록 구현했습니다.

핵심은 **질문마다 그 질문에 빠른 자료구조를 하나씩 붙이는 것**입니다. "이 키의 값은?"은 해시맵, "가장 오래 안 쓴 키는?"은 이중 연결 리스트, "가장 먼저 만료될 키는?"은 최소 힙이 답합니다.

`dict`, `set`, `collections`는 사용하지 않았고, 파이썬 `list`는 길이를 바꾸지 않는 고정 배열(`[None] * n`)로만 저장소에 사용했습니다.

## 주요 기능

| 명령어 | 설명 | 출력 예 |
|---|---|---|
| `SET key value` | 저장, LRU 갱신, 기존 TTL 초기화 | `OK` |
| `GET key` | 조회, 성공 시 LRU 갱신 | `"Alice"` / `(nil)` |
| `DEL key` | 삭제 | `(integer) 1` / `(integer) 0` |
| `EXISTS key` | 존재 확인 | `(integer) 1` / `(integer) 0` |
| `DBSIZE` | 키 개수 | `(integer) 2` |
| `KEYS` | 전체 키 목록 | `1. "user:2"` / `(empty array)` |
| `CONFIG SET maxmemory bytes` | 메모리 제한, 0은 무제한 | `OK` |
| `INFO memory` | 사용량, 제한, 제거 횟수 | `used_memory:22` 외 2줄 |
| `EXPIRE key seconds` | 만료 시간 설정, 0 이하는 즉시 삭제 | `(integer) 1` / `(integer) 0` |
| `TTL key` | 남은 초(내림) | `(integer) N` / `-1` / `-2` |
| `exit`, `quit` | 종료 | |

### 보너스 과제

| 항목 | 구현 | 확인 방법 |
|---|---|---|
| 1. 동적 배열 | `dynamic_array.py`: `append`/`get`/`set`/`remove`, 용량 2배 확장. 힙 저장소로 사용 | 테스트 |
| 2. 스택·큐·덱 | [`STACK_QUEUE_DEQUE.md`](STACK_QUEUE_DEQUE.md) 문서와 `stack_queue.py` 구현 | 테스트 |
| 3. 이진 트리 순회 | `binary_tree.py`: 전위·중위·후위·레벨 순회 | `python3 demo_trees.py` |
| 4. BST | `bst.py`: 삽입·탐색·삭제, 중위 순회 정렬 | `python3 demo_trees.py` |
| 5. Pub/Sub | `pubsub.py`: 구독자별 큐에 메시지 저장 | 아래 예시 |

| 명령어 | 설명 |
|---|---|
| `SUBSCRIBE channel [name]` | 구독 등록. `name`을 생략하면 `default` |
| `PUBLISH channel message` | 구독자 큐에 전달하고 받은 수를 반환 |
| `MESSAGES [name]` | 쌓인 메시지를 도착 순서대로 꺼냄 (이 프로젝트에서 추가한 명령) |

```text
mini-redis> SUBSCRIBE news bob
1. "subscribe"
2. "news"
3. (integer) 1
mini-redis> PUBLISH news "hello world"
(integer) 1
mini-redis> MESSAGES bob
1. "news" "hello world"
```

- 실제 Redis는 구독한 연결이 메시지를 기다리지만, 여기는 CLI 하나라서 **수신함에 쌓고 꺼내 보는 방식**으로 바꿨습니다.

## 개발 환경
- 언어/런타임: Python 3.8+ (3.8과 3.13에서 테스트)
- 외부 라이브러리: 없음
- 실행 방식: 로컬 터미널 REPL

## 배포 & 실행 방법
- GitHub 저장소: https://github.com/segretoo/codyssey-b5-1

```bash
git clone https://github.com/segretoo/codyssey-b5-1.git
cd codyssey-b5-1
python3 main.py                            # Mini Redis 실행
python3 demo_trees.py                      # 트리 순회·BST 데모
python3 -m unittest discover -s tests -v   # 테스트
```

```text
mini-redis> CONFIG SET maxmemory 30
OK
mini-redis> SET user:1 "Alice"
OK
mini-redis> SET user:2 "Bob"
OK
mini-redis> SET user:3 "Charlie"
OK
mini-redis> GET user:1
(nil)
mini-redis> INFO memory
used_memory:22
maxmemory:30
evicted_keys:1
```

## 프로젝트 구조
```
codyssey-b5-1/
├── main.py
├── demo_trees.py
├── STACK_QUEUE_DEQUE.md
├── mini_redis/
│   ├── linked_list.py
│   ├── dynamic_array.py
│   ├── hash_map.py
│   ├── min_heap.py
│   ├── store.py
│   ├── cli.py
│   ├── stack_queue.py
│   ├── binary_tree.py
│   ├── bst.py
│   └── pubsub.py
└── tests/
```
- `store.py`: 해시맵·LRU 리스트·TTL 힙을 묶어 저장 규칙을 처리
- `cli.py`: 입력 파싱과 Redis 스타일 출력

## 모듈 책임과 계층 분리
```
main.py → cli.py → store.py  → hash_map.py / linked_list.py / min_heap.py
                 → pubsub.py → hash_map.py / stack_queue.py
```
- `cli.py`: 파싱·검증·출력 담당, 자료구조 갱신 방법은 모름
- `store.py`: 저장 규칙 담당, 출력 형식은 모름
- 자료구조 모듈: 자기 연산만 담당, Redis 명령은 모름

## 학습 목표 & 설명

### 자료구조

**Q. 이중 연결 리스트의 모든 삽입·삭제·이동이 O(1)인 이유는?**
**바꿀 위치의 노드를 이미 알고 있으면, 주변 포인터 몇 개만 바꾸면 되기 때문입니다.**

- `Node`는 `prev`, `next`, `data`를 가집니다.
- 양 끝에 sentinel(빈 노드)을 둬서 "첫 노드인가, 비었는가" 분기가 없습니다.
- `insert_front`/`insert_back`은 `_link_after` 하나를 공유합니다.
- `remove_node`는 앞뒤 노드를 서로 이어 주고, `remove_front`/`remove_back`은 이를 재사용합니다.
- `move_to_front`는 같은 노드를 떼어 맨 앞에 다시 연결하므로, 밖에서 들고 있는 참조가 유지됩니다.

**Q. 해시 함수는 키를 어떻게 버킷 인덱스로 바꾸나요?**
**문자열 → UTF-8 바이트 → 32비트 정수(FNV-1a) → 버킷 수로 나눈 나머지 순서입니다.**

- 시작값 `0x811C9DC5`에 바이트마다 `XOR` 후 소수 `0x01000193`을 곱하고 32비트로 자릅니다.
- 예: `"a"` → `0xE40C292C` → `% 8` = 4번 버킷
- 예: `"user:1"` → `0x6D1A4ACB` → `% 8` = 3번, 버킷이 16개로 늘면 11번
- FNV-1a는 알려진 알고리즘이며 라이브러리 없이 직접 구현했습니다. 암호학적 해시는 아닙니다.

**Q. 충돌은 어떻게 해결하나요?**
**버킷마다 이중 연결 리스트를 두고, 같은 버킷에 온 `_Pair(key, value)`를 이어 붙입니다.**

- 조회는 `_find_node`가 해당 버킷의 체인만 훑으며 `key`를 비교합니다.
- LRU용으로 만든 리스트를 재사용해, 찾은 노드를 O(1)에 삭제합니다.
- 평균 O(1)이고, 모든 키가 한 버킷에 몰리면 O(n)입니다.

**Q. 로드 팩터가 0.75를 넘으면 어떻게 확장하나요?**
**2배 크기의 버킷 배열을 만들고, 모든 항목을 새 인덱스로 다시 넣습니다.**

- `put`에서 새 키를 넣은 뒤 `size / capacity > 0.75`인지 확인합니다. 8개 버킷이면 7번째 키에서 확장합니다.
- `_resize`: 기존 배열 보관 → 새 배열 생성 → `hash % new_capacity` 위치에 재배치
- 인덱스가 버킷 수에 따라 달라지므로 그대로 복사할 수 없습니다.
- 한 번은 O(n)이지만 용량이 2배씩 늘어 삽입의 분할 상환 비용은 O(1)입니다.

### LRU · TTL · 메모리

**Q. LRU에 해시맵과 이중 연결 리스트가 둘 다 필요한 이유는?**
**해시맵은 "어디 있는지", 리스트는 "얼마나 오래됐는지"를 담당합니다.**

- 해시맵만 있으면 가장 오래된 키를 찾으려고 전부 훑어야 합니다.
- 리스트만 있으면 특정 키를 찾는 데 O(n)이 걸립니다.
- `_Entry.lru_node`가 리스트 안의 자기 노드를 들고 있어, 조회(평균 O(1)) 후 이동(O(1))이 바로 이어집니다.
- 단일 연결 리스트라면 앞 노드를 찾는 데 O(n)이 필요합니다.

**Q. TTL 관리에 왜 힙을 썼나요?**
**필요한 것은 "가장 먼저 만료될 키" 하나이고, 최소 힙은 그것을 항상 루트에 둡니다.**

- 배열로 표현한 완전 이진 트리이며, 부모는 `(i - 1) // 2`입니다.
- `push`는 `_heapify_up`, `pop`은 `_heapify_down`으로 성질을 복구합니다. 둘 다 O(log n), `peek`은 O(1)입니다.
- 매번 전체 키를 검사하면 O(n), 정렬 배열은 삽입이 O(n)입니다.

**Q. `GET`은 어떤 순서로 동작하나요?**
**만료 정리 → 조회 → 없으면 `(nil)` → 있으면 LRU 갱신 → 값 반환입니다.**

- `_purge_expired`: 힙 루트의 만료 시각이 지난 동안 꺼내서, 데이터·LRU·`used_memory`에서 제거합니다.
- `_data.get(key)`: 만료된 키는 이미 지워졌으므로 "없는 키"가 됩니다.
- `move_to_front`: **조회에 성공한 경우에만** 실행합니다. 만료로 삭제된 키는 순서를 갱신할 대상이 없습니다.
- `EXISTS`, `TTL`은 확인용이라 LRU를 갱신하지 않습니다.

**Q. `DEL`하면 TTL 정보는 어떻게 되나요?**
**만료 시각은 엔트리와 함께 즉시 사라지고, 힙에 남은 옛 항목은 나중에 꺼낼 때 버립니다(lazy deletion).**

- `_remove`가 데이터·LRU 노드·`used_memory`를 한 번에 정리합니다.
- 힙은 중간 항목 위치를 모르기 때문에 바로 지우려면 O(n) 탐색이나 위치 색인이 필요합니다.
- `pop`한 `expire_at`이 현재 엔트리의 값과 다르면 무시합니다. 같은 이름으로 다시 `SET`해도 옛 TTL이 적용되지 않습니다.
- `SET`으로 덮어쓰면 `expire_at = None`이 되어 TTL이 초기화됩니다.

**Q. 메모리 제한을 넘으면 어떤 순서로 제거하나요?**
**크기 검사 → 저장과 `used_memory` 갱신 → 제한 이하가 될 때까지 맨 뒤 키 제거 → `evicted_keys` 누적입니다.**

- `used_memory = Σ(len(utf8(key)) + len(utf8(value)))`, 자료구조 오버헤드는 제외합니다.
- 만료 키를 먼저 정리하므로, 만료된 키는 `evicted_keys`에 세지 않습니다.
- 엔트리 하나가 `maxmemory`보다 크면 아무것도 바꾸지 않고 OOM 에러를 냅니다.
- 새 키는 크기를 더하고, 덮어쓰기는 이전 크기와의 차이만 반영합니다.
- `DEL`, 만료, 제거가 모두 `_remove`를 거쳐 사용량이 어긋나지 않습니다.

## 기능별 테스트/확인 방법
위에서부터 순서대로 입력하면 됩니다.

| 확인 항목 | 입력 | 기대 결과 |
|---|---|---|
| 기본 명령 | `SET a 1` → `SET b 2` → `GET a` → `DBSIZE` → `DEL b` → `DEL b` | `OK`, `OK`, `"1"`, `(integer) 2`, `(integer) 1`, `(integer) 0` |
| LRU 제거 | `CONFIG SET maxmemory 4` → `SET c 3` → `SET d 4` → `EXISTS a` | `OK`, `OK`, `OK`, `(integer) 0` |
| 메모리 정보 | `INFO memory` | `used_memory:4`, `maxmemory:4`, `evicted_keys:1` |
| OOM | `SET big 12345` | `(error) OOM command not allowed when used_memory > 'maxmemory'` |
| TTL | `EXPIRE d 100` → `TTL d` → `SET d 5` → `TTL d` | `(integer) 1`, `(integer) 99`, `OK`, `(integer) -1` |
| 즉시 만료 | `EXPIRE d 0` → `TTL d` | `(integer) 1`, `(integer) -2` |
| 에러 | `GET a b` / `EXPIRE c x` / `FOO` | 인자 개수 / 정수 / 알 수 없는 명령 에러 |

## 대용량 처리 / 성능 병목 분석

| 연산 | 시간복잡도 |
|---|---|
| `SET`, `GET`, `DEL`, `EXISTS` 본연의 작업 | 평균 O(1) |
| `EXPIRE` | O(log h), h는 힙 항목 수 |
| `KEYS` | O(버킷 수 + 키 수) |
| 만료 정리 / LRU 제거 | 만료 k개면 O(k log h) / 제거 m개면 평균 O(m) |

**실측** (Python 3.13, 2코어 클라우드 컨테이너, 1회 측정이라 환경에 따라 달라집니다)

| 항목 | 1만 건 | 10만 건 |
|---|---|---|
| `SET` 전체 | 0.10초 | 2.70초 |
| `GET` 전체 | 0.03초 | 0.22초 |
| `KEYS` 1회 | 0.007초 | 0.076초 |
| 같은 크기로 전체 재배치 1회 | 0.04초 | 1.35초 |
| 가장 긴 체인 | 4 | 5 |
| 파이썬 추적 메모리 / `used_memory` | 8.1MB / 0.09MB | 103MB / 0.99MB |

**Q. 데이터가 10만 건이 되면 어디가 병목이고, 어떻게 개선하나요?**
**체인 길이는 짧게 유지되지만, 리해싱 순간의 지연과 객체 메모리, 전체 순회 명령이 문제입니다.**

- **리해싱 지연**: 한 `SET`이 전체 재배치를 떠안습니다. → 두 테이블을 두고 명령마다 조금씩 옮기는 점진적 리해싱
- **메모리**: 빈 버킷에도 리스트 객체와 sentinel 2개가 있습니다. → 버킷 리스트를 첫 삽입 때 만들기
- **`KEYS`**: 전부 훑고, 버킷은 줄어들지 않습니다. → 커서로 나눠 읽는 `SCAN` 방식, 버킷 축소
- **동시 만료**: 많은 키가 한꺼번에 만료되면 다음 명령이 느려집니다. → 명령당 정리 개수 제한 (이 경우 조회 시 만료 확인을 별도로 해야 함)
- **옛 힙 항목**: `EXPIRE`를 반복하면 힙이 커집니다. → 옛 항목 비율이 높으면 힙 재구성

## 확장 설계 (구현하지 않고 검토한 내용)

**Q. LRU 대신 LFU를 구현하려면 구조를 어떻게 바꾸나요?**
**접근 빈도별 리스트를 두고, 빈도가 가장 낮은 리스트에서 제거합니다.**

- 엔트리에 `freq`와 "내가 속한 빈도 묶음, 그 안의 내 노드"를 저장합니다.
- 빈도 묶음들도 이중 연결 리스트로 빈도 오름차순 연결합니다. 각 묶음은 키 리스트를 가집니다.
- 접근하면 키를 `freq + 1` 묶음으로 옮깁니다. 없으면 바로 뒤에 만들고, 빈 묶음은 지웁니다. 모두 O(1)입니다.
- 지금 리스트에는 중간에 넣는 `insert_after`를 추가해야 합니다.
- 빈도가 같으면 그 안에서 LRU로 고릅니다.
- 주의: 방금 넣은 키(`freq` 1)가 바로 제거될 수 있고, 과거에 인기 있던 키는 계속 남습니다. 새 키 보호와 빈도 감쇠가 필요합니다.
- 최근에 쓴 것이 다시 쓰이면 LRU, 꾸준히 인기 있는 키가 있으면 LFU가 유리합니다.

**Q. `used_memory`에 자료구조 오버헤드를 포함하면 무엇이 달라지나요?**
**같은 `maxmemory`에 들어가는 키가 줄고, 구현 방식에 따라 결과가 달라져 공정한 비교가 어려워집니다.**

- 예시 시나리오(제한 30)에 엔트리당 16바이트를 가정하면, `evicted_keys`는 1이 아니라 2가 되고 `user:3`만 남습니다.
- 실제 오버헤드는 언어·버전·플랫폼·노드 설계에 따라 다릅니다. 작은 값일수록 비중이 커집니다.
- 버킷 확장 때 사용량이 계단식으로 뛰어, `SET` 한 번에 여러 키가 제거될 수 있습니다.
- 보정안: 채점 기준에 **엔트리당 고정 오버헤드 상수**를 명시하고 버킷 배열은 제외합니다.
- 데이터 사용량과 오버헤드를 `INFO memory`에 따로 표시하면 두 모델을 함께 비교할 수 있습니다.

## 설계 Trade-off

| 결정 | 선택 | 감수한 것 |
|---|---|---|
| 힙에서 TTL 제거 | lazy deletion | 옛 항목이 원래 만료 시각까지 힙에 남음 |
| 만료 처리 시점 | 저장소 명령 실행 직전 | 입력이 없으면 메모리에 남아 있다가 다음 명령 때 삭제 |
| `maxmemory` 하향 | 명세대로 다음 `SET` 이후 제거 | 그 전까지 `used_memory`가 제한보다 클 수 있음 |
| 트리 순회 | 재귀 대신 직접 만든 스택·큐 | 코드가 조금 길지만 한쪽으로 치우친 트리에서도 동작 |
| Pub/Sub 수신함 | 길이 제한 없음 | 꺼내지 않으면 계속 쌓이며 `used_memory`에 포함되지 않음 |

## 배운 것 & 마무리
> 이 프로젝트를 통해 답할 수 있게 된 질문: **"Redis는 왜 키 조회, 오래된 키 제거, 만료 관리를 빠르게 할 수 있을까?"**

**자료구조** — 해시맵, 체이닝, 로드 팩터, 이중 연결 리스트, 최소 힙, 동적 배열, 스택·큐·덱, 이진 트리, BST

**시스템** — LRU, TTL, lazy deletion, Pub/Sub, REPL

## 참고 / 트러블슈팅
- `TTL`은 남은 초를 내림하므로 `EXPIRE key 3` 직후에는 `2`가 보입니다.
- 만료 계산은 시스템 시각 변경의 영향을 받지 않는 `time.monotonic()`을 씁니다.
- 한글 한 글자는 UTF-8로 3바이트입니다.
- 값에 공백이 있으면 큰따옴표로 감싸야 합니다.
- BST는 균형을 맞추지 않아, 정렬된 값을 순서대로 넣으면 O(n)이 됩니다.
