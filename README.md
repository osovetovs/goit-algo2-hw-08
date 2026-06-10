# goit-algo2-hw-08

Homework for the module **Algorithms for Optimization and Resource Management**.

The project contains two tasks:

1. **Task 1** — optimization of repeated range sum queries using an LRU cache.
2. **Task 2** — implementation of a chat message rate limiter using the Sliding Window algorithm.

The code uses reStructuredText-style docstrings.

## Project Structure

```text
goit-algo2-hw-08/
├── task1.py
├── task2.py
├── README.md
└── .gitignore
```

## Requirements

- Python 3.13+
- No external dependencies are required.

Only standard Python libraries are used:

- `collections`
- `random`
- `time`
- `typing`

## Task 1: LRU Cache Optimization

The first task demonstrates how an LRU cache improves performance for repeated range sum queries.

The program processes two types of queries:

- `Range(L, R)` — calculates the sum of elements in `array[L:R + 1]`
- `Update(index, value)` — updates one array element

Implemented functions:

- `range_sum_no_cache(array, left, right)`
- `update_no_cache(array, index, value)`
- `range_sum_with_cache(array, left, right)`
- `update_with_cache(array, index, value)`

The cache capacity is set to `1000`.

When an element is updated, all cached ranges containing that index are invalidated.

### Run Task 1

```bash
python task1.py
```

### Sample Output

```text
Без кешу : 13.05 c
LRU-кеш : 4.78 c (прискорення ×2.7)
```

## Task 2: Sliding Window Rate Limiter

The second task implements a rate limiter for a chat system.

The limiter uses the Sliding Window algorithm and stores message timestamps in `collections.deque`.

Default settings:

- `window_size = 10` seconds
- `max_requests = 1`

Implemented class:

- `SlidingWindowRateLimiter`

Implemented methods:

- `_cleanup_window(user_id, current_time)`
- `can_send_message(user_id)`
- `record_message(user_id)`
- `time_until_next_allowed(user_id)`

### Run Task 2

```bash
python task2.py
```

### Sample Output

```text
=== Симуляція потоку повідомлень ===
Повідомлення  1 | Користувач 2 | ✓
Повідомлення  2 | Користувач 3 | ✓
Повідомлення  3 | Користувач 4 | ✓
Повідомлення  4 | Користувач 5 | ✓
Повідомлення  5 | Користувач 1 | ✓
Повідомлення  6 | Користувач 2 | × (очікування 7.2с)
Повідомлення  7 | Користувач 3 | × (очікування 6.7с)
Повідомлення  8 | Користувач 4 | × (очікування 6.7с)
Повідомлення  9 | Користувач 5 | × (очікування 7.4с)
Повідомлення 10 | Користувач 1 | × (очікування 8.1с)

Очікуємо 4 секунди...

=== Нова серія повідомлень після очікування ===
Повідомлення 11 | Користувач 2 | × (очікування 0.8с)
Повідомлення 12 | Користувач 3 | × (очікування 0.3с)
Повідомлення 13 | Користувач 4 | × (очікування 0.5с)
Повідомлення 14 | Користувач 5 | × (очікування 1.1с)
Повідомлення 15 | Користувач 1 | × (очікування 1.4с)
Повідомлення 16 | Користувач 2 | ✓
Повідомлення 17 | Користувач 3 | ✓
Повідомлення 18 | Користувач 4 | ✓
Повідомлення 19 | Користувач 5 | ✓
Повідомлення 20 | Користувач 1 | ✓
```

The exact waiting time may differ between runs because the demo uses random delays between messages.
