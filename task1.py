import random
import time
from collections import OrderedDict
from typing import List, Tuple


class LRUCache:
    """
    Simple LRU cache implementation based on ``OrderedDict``.

    The cache stores range-sum results where the key is a tuple
    ``(left, right)`` and the value is the calculated sum.

    :param capacity: Maximum number of items stored in the cache.
    :type capacity: int
    """

    def __init__(self, capacity: int = 1000) -> None:
        self.capacity = capacity
        self.cache: OrderedDict[Tuple[int, int], int] = OrderedDict()

    def get(self, key: Tuple[int, int]) -> int:
        """
        Return cached value by key.

        If the key exists, it is moved to the end of the ordered dictionary,
        marking it as recently used.

        :param key: Cache key represented as ``(left, right)``.
        :type key: tuple[int, int]
        :return: Cached value or ``-1`` if the key is missing.
        :rtype: int
        """

        if key not in self.cache:
            return -1

        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key: Tuple[int, int], value: int) -> None:
        """
        Add or update a value in the cache.

        If the cache size exceeds its capacity, the least recently used item
        is removed.

        :param key: Cache key represented as ``(left, right)``.
        :type key: tuple[int, int]
        :param value: Range sum value.
        :type value: int
        :return: None
        :rtype: None
        """

        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def delete(self, key: Tuple[int, int]) -> None:
        """
        Delete a value from the cache by key.

        :param key: Cache key represented as ``(left, right)``.
        :type key: tuple[int, int]
        :return: None
        :rtype: None
        """

        if key in self.cache:
            del self.cache[key]

    def keys(self) -> List[Tuple[int, int]]:
        """
        Return current cache keys as a list.

        A list copy is returned so the cache can be safely modified while
        iterating over keys.

        :return: List of cache keys.
        :rtype: list[tuple[int, int]]
        """

        return list(self.cache.keys())

    def clear(self) -> None:
        """
        Remove all cached values.

        :return: None
        :rtype: None
        """

        self.cache.clear()


cache = LRUCache(capacity=1000)


def range_sum_no_cache(array: List[int], left: int, right: int) -> int:
    """
    Calculate the sum of array elements without cache.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param left: Left border of the range.
    :type left: int
    :param right: Right border of the range.
    :type right: int
    :return: Sum of elements from ``left`` to ``right`` inclusive.
    :rtype: int
    """

    return sum(array[left:right + 1])


def update_no_cache(array: List[int], index: int, value: int) -> None:
    """
    Update an array element without cache invalidation.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param index: Index of the element to update.
    :type index: int
    :param value: New value.
    :type value: int
    :return: None
    :rtype: None
    """

    array[index] = value


def range_sum_with_cache(array: List[int], left: int, right: int) -> int:
    """
    Calculate the sum of array elements using LRU cache.

    If the range is already cached, the cached value is returned. Otherwise,
    the sum is calculated and stored in the cache.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param left: Left border of the range.
    :type left: int
    :param right: Right border of the range.
    :type right: int
    :return: Sum of elements from ``left`` to ``right`` inclusive.
    :rtype: int
    """

    key = (left, right)
    cached_value = cache.get(key)

    if cached_value != -1:
        return cached_value

    result = sum(array[left:right + 1])
    cache.put(key, result)

    return result


def update_with_cache(array: List[int], index: int, value: int) -> None:
    """
    Update an array element and invalidate affected cached ranges.

    Every cached range containing the updated index is removed from the cache.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param index: Index of the element to update.
    :type index: int
    :param value: New value.
    :type value: int
    :return: None
    :rtype: None
    """

    array[index] = value

    for left, right in cache.keys():
        if left <= index <= right:
            cache.delete((left, right))


def make_queries(
    n: int,
    q: int,
    hot_pool: int = 30,
    p_hot: float = 0.95,
    p_update: float = 0.03,
) -> List[Tuple[str, int, int]]:
    """
    Generate test queries for range sums and updates.

    Most range queries are selected from a small pool of hot ranges to show
    the benefit of caching repeated requests.

    :param n: Array size.
    :type n: int
    :param q: Number of queries.
    :type q: int
    :param hot_pool: Number of frequently used ranges.
    :type hot_pool: int
    :param p_hot: Probability of selecting a hot range.
    :type p_hot: float
    :param p_update: Probability of generating an update query.
    :type p_update: float
    :return: List of generated queries.
    :rtype: list[tuple[str, int, int]]
    """

    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]

    queries = []

    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)

            queries.append(("Range", left, right))

    return queries


def run_without_cache(array: List[int], queries: List[Tuple[str, int, int]]) -> int:
    """
    Execute all queries without cache.

    A checksum is used to verify that cached and non-cached versions return
    identical results.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param queries: List of range and update queries.
    :type queries: list[tuple[str, int, int]]
    :return: Checksum of all range query results.
    :rtype: int
    """

    checksum = 0

    for operation, first, second in queries:
        if operation == "Range":
            checksum += range_sum_no_cache(array, first, second)
        elif operation == "Update":
            update_no_cache(array, first, second)

    return checksum


def run_with_cache(array: List[int], queries: List[Tuple[str, int, int]]) -> int:
    """
    Execute all queries using LRU cache.

    A checksum is used to verify that cached and non-cached versions return
    identical results.

    :param array: Source array of positive integers.
    :type array: list[int]
    :param queries: List of range and update queries.
    :type queries: list[tuple[str, int, int]]
    :return: Checksum of all range query results.
    :rtype: int
    """

    checksum = 0

    for operation, first, second in queries:
        if operation == "Range":
            checksum += range_sum_with_cache(array, first, second)
        elif operation == "Update":
            update_with_cache(array, first, second)

    return checksum


def main() -> None:
    """
    Run the performance comparison between cached and non-cached processing.

    :raises ValueError: If cached and non-cached results are different.
    :return: None
    :rtype: None
    """

    random.seed(42)

    n = 100_000
    q = 50_000

    original_array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    array_no_cache = original_array.copy()
    array_with_cache = original_array.copy()

    start = time.perf_counter()
    checksum_no_cache = run_without_cache(array_no_cache, queries)
    time_no_cache = time.perf_counter() - start

    cache.clear()

    start = time.perf_counter()
    checksum_with_cache = run_with_cache(array_with_cache, queries)
    time_with_cache = time.perf_counter() - start

    if checksum_no_cache != checksum_with_cache:
        raise ValueError("Results are different. Cache logic is incorrect.")

    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0

    print(f"Без кешу : {time_no_cache:.2f} c")
    print(f"LRU-кеш : {time_with_cache:.2f} c (прискорення ×{speedup:.1f})")


if __name__ == "__main__":
    main()