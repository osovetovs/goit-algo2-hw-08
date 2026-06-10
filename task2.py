import random
import time
from collections import deque
from typing import Deque, Dict


class SlidingWindowRateLimiter:
    """
    Rate limiter based on the Sliding Window algorithm.

    The limiter stores timestamps of user messages in ``collections.deque``.
    Before every check or write operation, old timestamps outside the active
    window are removed.

    :param window_size: Time window size in seconds.
    :type window_size: int
    :param max_requests: Maximum number of messages allowed inside the window.
    :type max_requests: int
    """

    def __init__(self, window_size: int = 10, max_requests: int = 1) -> None:
        self.window_size = window_size
        self.max_requests = max_requests
        self.user_requests: Dict[str, Deque[float]] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """
        Remove expired message timestamps for a user.

        If no active timestamps remain, the user is removed from the internal
        storage.

        :param user_id: User identifier.
        :type user_id: str
        :param current_time: Current timestamp from ``time.monotonic()``.
        :type current_time: float
        :return: None
        :rtype: None
        """

        if user_id not in self.user_requests:
            return

        requests = self.user_requests[user_id]

        while requests and current_time - requests[0] >= self.window_size:
            requests.popleft()

        if not requests:
            del self.user_requests[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """
        Check whether a user can send a message now.

        :param user_id: User identifier.
        :type user_id: str
        :return: ``True`` if the user can send a message, otherwise ``False``.
        :rtype: bool
        """

        current_time = time.monotonic()
        self._cleanup_window(user_id, current_time)

        if user_id not in self.user_requests:
            return True

        return len(self.user_requests[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """
        Try to record a new message for a user.

        The message is recorded only if the user has not exceeded the allowed
        number of messages in the current sliding window.

        :param user_id: User identifier.
        :type user_id: str
        :return: ``True`` if the message was recorded, otherwise ``False``.
        :rtype: bool
        """

        current_time = time.monotonic()
        self._cleanup_window(user_id, current_time)

        if user_id not in self.user_requests:
            self.user_requests[user_id] = deque()

        if len(self.user_requests[user_id]) >= self.max_requests:
            return False

        self.user_requests[user_id].append(current_time)

        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        """
        Calculate how many seconds remain before the next allowed message.

        :param user_id: User identifier.
        :type user_id: str
        :return: Waiting time in seconds. Returns ``0.0`` if sending is allowed.
        :rtype: float
        """

        current_time = time.monotonic()
        self._cleanup_window(user_id, current_time)

        if user_id not in self.user_requests:
            return 0.0

        requests = self.user_requests[user_id]

        if len(requests) < self.max_requests:
            return 0.0

        oldest_request_time = requests[0]
        wait_time = self.window_size - (current_time - oldest_request_time)

        return max(0.0, wait_time)


def test_rate_limiter() -> None:
    """
    Demonstrate the rate limiter behavior with several users.

    The demo sends messages from five users. Each user can send only one
    message per ten-second window.

    :return: None
    :rtype: None
    """

    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Симуляція потоку повідомлень ===")

    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )

        time.sleep(random.uniform(0.1, 1.0))

    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")

    for message_id in range(11, 21):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )

        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()