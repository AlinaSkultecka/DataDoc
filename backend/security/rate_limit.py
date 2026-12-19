"""Thread-safe sliding-window rate limiting."""

import math
import time

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class RateLimitResult:
    """Result of a rate limit check."""

    allowed: bool
    remaining: int
    retry_after: int = 0


class SlidingWindowRateLimiter:
    """Limit requests within a rolling time window."""

    def __init__(
        self,
        max_attempts: int = 10,
        window_seconds: int = 60,
        max_keys: int = 10_000,
        clock: Callable[[], float] = time.monotonic,
    ):
        if max_attempts <= 0:
            raise ValueError(
                "max_attempts must be positive."
            )

        if window_seconds <= 0:
            raise ValueError(
                "window_seconds must be positive."
            )

        if max_keys <= 0:
            raise ValueError(
                "max_keys must be positive."
            )

        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self.max_keys = max_keys

        self._clock = clock
        self._lock = Lock()

        self._attempts: dict[
            str, deque[float]
        ] = {}

    def _remove_expired(
        self,
        attempts: deque[float],
        now: float,
    ) -> None:
        """Remove timestamps outside the time window."""

        cutoff = now - self.window_seconds

        while attempts and attempts[0] <= cutoff:
            attempts.popleft()

    def _cleanup(self, now: float) -> None:
        """Remove inactive rate limiting keys."""

        expired_keys = []

        for key, attempts in self._attempts.items():
            self._remove_expired(attempts, now)

            if not attempts:
                expired_keys.append(key)

        for key in expired_keys:
            del self._attempts[key]

    def check(self, key: str) -> RateLimitResult:
        """Check and record an allowed request."""

        if not isinstance(key, str) or not key:
            raise ValueError(
                "Rate limit key must be a non-empty string."
            )

        with self._lock:
            now = self._clock()

            attempts = self._attempts.get(key)

            if attempts is None:

                # Bound memory consumption.
                if len(self._attempts) >= self.max_keys:
                    self._cleanup(now)

                if len(self._attempts) >= self.max_keys:
                    return RateLimitResult(
                        allowed=False,
                        remaining=0,
                        retry_after=self.window_seconds,
                    )

                attempts = deque()

                self._attempts[key] = attempts

            self._remove_expired(attempts, now)

            if len(attempts) >= self.max_attempts:

                retry_after = math.ceil(
                    attempts[0]
                    + self.window_seconds
                    - now
                )

                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    retry_after=max(1, retry_after),
                )

            attempts.append(now)

            return RateLimitResult(
                allowed=True,
                remaining=(
                    self.max_attempts - len(attempts)
                ),
            )

    def reset(self) -> None:
        """Clear all rate limiting state."""

        with self._lock:
            self._attempts.clear()