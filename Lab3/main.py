from __future__ import annotations

import argparse
import math
import time

try:
    from series_kernel import logarithm_series
except ImportError:
    from series import logarithm_series


def check_algorithm() -> None:
    tests = ((0.0, 10), (0.5, 100), (1.0, 10_000), (-0.5, 100))
    for x, n in tests:
        actual = logarithm_series(x, n)
        expected = math.log1p(x)
        tolerance = 2e-4 if x == 1.0 else 1e-7
        if not math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance):
            raise AssertionError(f"x={x}, n={n}: {actual} != {expected}")


def measure(x: float, n: int, repeats: int) -> list[float]:
    function = lambda: logarithm_series(x, n)
    function()
    values = []
    for _ in range(repeats):
        start = time.perf_counter()
        function()
        values.append(time.perf_counter() - start)
    return values


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Лабораторная работа №3: анализ реализации ряда ln(1+x)"
    )
    parser.add_argument("--x", type=float, default=1.0)
    parser.add_argument("--n", type=int, default=10_000)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()

    if not -1 < args.x <= 1:
        parser.error("x должно удовлетворять условию -1 < x <= 1")
    if args.n < 1 or args.repeats < 1:
        parser.error("n и repeats должны быть положительными")

    check_algorithm()
    values = measure(args.x, args.n, args.repeats)

    print(f"x = {args.x}, n = {args.n}")
    print(f"результат: {logarithm_series(args.x, args.n):.12f}")
    print("измерения, с:", ", ".join(f"{value:.6f}" for value in values))
    print(f"минимум: {min(values):.6f} с")
    print(f"медиана: {sorted(values)[len(values) // 2]:.6f} с")


if __name__ == "__main__":
    main()