"""Mathematical utility functions."""

from collections.abc import Sequence


def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp a value between min_value and max_value."""
    if min_value > max_value:
        raise ValueError("min_value must be <= max_value")
    return max(min_value, min(max_value, value))


def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation between start and end.

    t=0 returns start, t=1 returns end.
    """
    return start + (end - start) * t


def moving_average(data: Sequence[float], window_size: int) -> list[float]:
    """Calculate the moving average of a data sequence.

    Returns a list of averages, one for each valid window position.
    """
    if window_size <= 0:
        raise ValueError("window_size must be positive")
    if window_size > len(data):
        raise ValueError("window_size cannot exceed data length")

    result = []
    for i in range(len(data) - window_size + 1):
        window = data[i : i + window_size]
        result.append(sum(window) / window_size)
    return result


def factorial(n: int) -> int:
    """Calculate the factorial of a non-negative integer."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if n <= 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def fibonacci(n: int) -> list[int]:
    """Generate the first n Fibonacci numbers."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if n == 0:
        return []
    if n == 1:
        return [0]

    fibs = [0, 1]
    for _ in range(2, n):
        fibs.append(fibs[-1] + fibs[-2])
    return fibs


def is_prime(n: int) -> bool:
    """Check if a number is prime."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True
