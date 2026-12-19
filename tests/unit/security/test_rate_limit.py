"""Unit tests for sliding-window rate limiting."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.security.rate_limit import (
    SlidingWindowRateLimiter,
)


class FakeClock:
    """Controllable clock for deterministic tests."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def limiter(clock):
    return SlidingWindowRateLimiter(
        max_attempts=3,
        window_seconds=60,
        max_keys=10,
        clock=clock,
    )


def test_first_request_is_allowed(limiter):
    result = limiter.check("client-1")

    assert result.allowed
    assert result.remaining == 2
    assert result.retry_after == 0


def test_remaining_attempts_decrease(limiter):
    assert limiter.check("client-1").remaining == 2
    assert limiter.check("client-1").remaining == 1
    assert limiter.check("client-1").remaining == 0


def test_limit_is_enforced(limiter):
    for _ in range(3):
        assert limiter.check("client-1").allowed

    result = limiter.check("client-1")

    assert not result.allowed
    assert result.remaining == 0
    assert result.retry_after == 60


def test_clients_have_independent_limits(limiter):
    for _ in range(3):
        limiter.check("client-1")

    assert not limiter.check("client-1").allowed

    assert limiter.check("client-2").allowed


def test_window_expiration(limiter, clock):
    for _ in range(3):
        limiter.check("client-1")

    clock.advance(60)

    result = limiter.check("client-1")

    assert result.allowed
    assert result.remaining == 2


def test_sliding_window(limiter, clock):
    limiter.check("client-1")

    clock.advance(20)

    limiter.check("client-1")

    clock.advance(20)

    limiter.check("client-1")

    assert not limiter.check("client-1").allowed

    clock.advance(20)

    result = limiter.check("client-1")

    assert result.allowed
    assert result.remaining == 0


def test_retry_after_decreases(limiter, clock):
    for _ in range(3):
        limiter.check("client-1")

    clock.advance(25)

    result = limiter.check("client-1")

    assert result.retry_after == 35


def test_retry_after_rounds_up(limiter, clock):
    for _ in range(3):
        limiter.check("client-1")

    clock.advance(59.5)

    result = limiter.check("client-1")

    assert not result.allowed
    assert result.retry_after == 1


def test_rejected_requests_do_not_extend_window(
    limiter,
    clock,
):
    for _ in range(3):
        limiter.check("client-1")

    clock.advance(30)

    for _ in range(10):
        assert not limiter.check("client-1").allowed

    clock.advance(30)

    assert limiter.check("client-1").allowed


def test_reset_clears_state(limiter):
    for _ in range(3):
        limiter.check("client-1")

    assert not limiter.check("client-1").allowed

    limiter.reset()

    assert limiter.check("client-1").allowed


@pytest.mark.parametrize(
    "key",
    ["", None, 123],
)
def test_invalid_key(limiter, key):
    with pytest.raises(ValueError):
        limiter.check(key)


@pytest.mark.parametrize(
    "value",
    [0, -1],
)
def test_invalid_max_attempts(value):
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            max_attempts=value
        )


@pytest.mark.parametrize(
    "value",
    [0, -1],
)
def test_invalid_window(value):
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            window_seconds=value
        )


@pytest.mark.parametrize(
    "value",
    [0, -1],
)
def test_invalid_max_keys(value):
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            max_keys=value
        )


def test_key_capacity_is_bounded(clock):
    limiter = SlidingWindowRateLimiter(
        max_keys=2,
        clock=clock,
    )

    assert limiter.check("client-1").allowed
    assert limiter.check("client-2").allowed

    result = limiter.check("client-3")

    assert not result.allowed
    assert result.retry_after == 60


def test_expired_keys_are_cleaned_up(clock):
    limiter = SlidingWindowRateLimiter(
        max_keys=2,
        window_seconds=60,
        clock=clock,
    )

    limiter.check("client-1")
    limiter.check("client-2")

    clock.advance(60)

    assert limiter.check("client-3").allowed


def test_cleanup_preserves_active_keys(clock):
    limiter = SlidingWindowRateLimiter(
        max_keys=2,
        max_attempts=1,
        window_seconds=60,
        clock=clock,
    )

    limiter.check("client-1")

    clock.advance(30)

    limiter.check("client-2")

    clock.advance(30)

    assert limiter.check("client-3").allowed

    assert not limiter.check("client-2").allowed


def test_concurrent_requests_are_limited(clock):
    limiter = SlidingWindowRateLimiter(
        max_attempts=10,
        window_seconds=60,
        clock=clock,
    )

    def send_request(_):
        return limiter.check("client-1").allowed

    with ThreadPoolExecutor(
        max_workers=16
    ) as executor:

        results = list(
            executor.map(
                send_request,
                range(100),
            )
        )

    assert sum(results) == 10