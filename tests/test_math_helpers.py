"""Tests for math helper utilities."""

import pytest

from src.utils.math_helpers import (
    clamp,
    factorial,
    fibonacci,
    is_prime,
    lerp,
    moving_average,
)


class TestClamp:
    def test_value_within_range(self):
        assert clamp(5, 0, 10) == 5

    def test_value_below_min(self):
        assert clamp(-5, 0, 10) == 0

    def test_value_above_max(self):
        assert clamp(15, 0, 10) == 10

    def test_value_at_min(self):
        assert clamp(0, 0, 10) == 0

    def test_value_at_max(self):
        assert clamp(10, 0, 10) == 10

    def test_negative_range(self):
        assert clamp(-3, -10, -1) == -3

    def test_float_values(self):
        assert clamp(3.7, 1.5, 5.5) == 3.7

    def test_invalid_range_raises(self):
        with pytest.raises(ValueError, match="min_value must be <= max_value"):
            clamp(5, 10, 0)


class TestLerp:
    def test_t_zero(self):
        assert lerp(0, 10, 0) == 0

    def test_t_one(self):
        assert lerp(0, 10, 1) == 10

    def test_t_half(self):
        assert lerp(0, 10, 0.5) == 5

    def test_negative_values(self):
        assert lerp(-10, 10, 0.5) == 0

    def test_t_beyond_one(self):
        assert lerp(0, 10, 2) == 20

    def test_t_negative(self):
        assert lerp(0, 10, -1) == -10

    def test_same_start_end(self):
        assert lerp(5, 5, 0.5) == 5


class TestMovingAverage:
    def test_basic(self):
        result = moving_average([1, 2, 3, 4, 5], 3)
        assert result == [2.0, 3.0, 4.0]

    def test_window_size_one(self):
        result = moving_average([1, 2, 3], 1)
        assert result == [1.0, 2.0, 3.0]

    def test_window_equals_data(self):
        result = moving_average([1, 2, 3], 3)
        assert result == [2.0]

    def test_float_data(self):
        result = moving_average([1.5, 2.5, 3.5], 2)
        assert result == [2.0, 3.0]

    def test_zero_window_raises(self):
        with pytest.raises(ValueError, match="window_size must be positive"):
            moving_average([1, 2, 3], 0)

    def test_negative_window_raises(self):
        with pytest.raises(ValueError, match="window_size must be positive"):
            moving_average([1, 2, 3], -1)

    def test_window_exceeds_data_raises(self):
        with pytest.raises(ValueError, match="window_size cannot exceed data length"):
            moving_average([1, 2], 3)


class TestFactorial:
    def test_zero(self):
        assert factorial(0) == 1

    def test_one(self):
        assert factorial(1) == 1

    def test_small_number(self):
        assert factorial(5) == 120

    def test_larger_number(self):
        assert factorial(10) == 3628800

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="non-negative integer"):
            factorial(-1)

    def test_float_raises(self):
        with pytest.raises(ValueError, match="non-negative integer"):
            factorial(3.5)


class TestFibonacci:
    def test_zero(self):
        assert fibonacci(0) == []

    def test_one(self):
        assert fibonacci(1) == [0]

    def test_two(self):
        assert fibonacci(2) == [0, 1]

    def test_ten(self):
        assert fibonacci(10) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="non-negative integer"):
            fibonacci(-1)

    def test_float_raises(self):
        with pytest.raises(ValueError, match="non-negative integer"):
            fibonacci(2.5)


class TestIsPrime:
    def test_zero_not_prime(self):
        assert is_prime(0) is False

    def test_one_not_prime(self):
        assert is_prime(1) is False

    def test_two_is_prime(self):
        assert is_prime(2) is True

    def test_three_is_prime(self):
        assert is_prime(3) is True

    def test_four_not_prime(self):
        assert is_prime(4) is False

    def test_large_prime(self):
        assert is_prime(97) is True

    def test_large_non_prime(self):
        assert is_prime(100) is False

    def test_negative_not_prime(self):
        assert is_prime(-7) is False

    def test_even_not_prime(self):
        assert is_prime(12) is False

    def test_odd_composite(self):
        assert is_prime(9) is False

    def test_odd_composite_larger(self):
        assert is_prime(25) is False
