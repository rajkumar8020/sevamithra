import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, status


def parse_rate_limit(spec: str) -> tuple[int, int]:
    """Parse '<count>/<unit>' rate limit specs like '20/minute' into (count, seconds)."""
    count_str, unit = spec.strip().lower().split("/", maxsplit=1)
    count = int(count_str)
    unit_seconds = {
        "second": 1,
        "minute": 60,
        "hour": 3600,
    }.get(unit, 60)
    return count, unit_seconds


class InMemoryRateLimiter:
    """Thread-safe sliding-window rate limiter keyed by client identifier."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, limit_spec: str) -> None:
        """Raise HTTP 429 if key exceeded limit_spec within the current window."""
        max_calls, window_seconds = parse_rate_limit(limit_spec)
        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_calls:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again shortly.",
                )
            bucket.append(now)

    def reset(self) -> None:
        """Clear all recorded rate-limit timestamps (useful in tests)."""
        with self._lock:
            self._hits.clear()


chat_rate_limiter = InMemoryRateLimiter()
login_rate_limiter = InMemoryRateLimiter()
