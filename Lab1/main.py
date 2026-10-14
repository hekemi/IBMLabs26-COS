# Лабораторная работа № 1, вариант 6.

# Запуск:
#     python3 Lab1/main.py
#     python3 Lab1/main.py --n 1000000 --x 1

import argparse
import math
import statistics
import time
from typing import Callable

from series import logarithm_series


REPEATS = 5
TARGET_SECONDS = 3.0

# Пункт 3. Проверка выполняется до начала измерений.
def test_algorithm() -> None:
    tests = ((0.0, 10), (0.5, 100), (1.0, 10_000), (-0.5, 100))
    for x, n in tests:
        actual = logarithm_series(x, n)
        expected = math.log1p(x)
        tolerance = 2e-4 if x == 1.0 else 1e-7
        assert math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance)

# Пункт 5. Подбор N для одного вызова длительностью около 15 секунд.
def find_n(x: float, target_seconds: float) -> int:
    probe_n = 100_000
    start = time.perf_counter_ns()
    logarithm_series(x, probe_n)
    probe_time = (time.perf_counter_ns() - start) / 1_000_000_000
    n = max(1, round(probe_n * target_seconds / probe_time))
    print(f"Подобрано N = {n} (целевая длительность одного вызова: около {target_seconds} с)")
    return n


# Пункты 4 и 6. Прогрев и пять независимых измерений.
def measure(
    function: Callable[[], float],
    timer: Callable[[], int],
    repeats: int,
) -> list[float]:
    function()
    results = []
    for _ in range(repeats):
        start = timer()
        function()
        results.append((timer() - start) / 1_000_000_000)
    return results


# Пункт 7. Вывод статистики серии измерений.
def print_statistics(name: str, values: list[float]) -> None:
    minimum = min(values)
    median = statistics.median(values)
    maximum = max(values)
    relative_range = (maximum - minimum) / median
    print(f"\n{name}")
    print("  результаты:", ", ".join(f"{value:.6f} с" for value in values))
    print(f"  минимум: {minimum:.6f} с")
    print(f"  медиана: {median:.6f} с")
    print(f"  максимум: {maximum:.6f} с")
    print(f"  относительный размах: {relative_range:.2%}")
    if relative_range <= 0.02:
        print("  оценка относительной погрешности: не более 1% (половина размаха)")
    else:
        print("  оценка относительной погрешности: более 1%; измерения нестабильны")


def main() -> None:
    parser = argparse.ArgumentParser(description="Вариант 6: ln(1+x)")
    parser.add_argument("--x", type=float, default=1.0, help="аргумент, -1 < x <= 1")
    parser.add_argument(
        "--n",
        type=int,
        help="N; если не задано, N подбирается для времени около 15 секунд",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=REPEATS,
        help=f"число повторных измерений (по умолчанию: {REPEATS})",
    )
    parser.add_argument(
        "--target-seconds",
        type=float,
        default=TARGET_SECONDS,
        help=f"целевая длительность одного вызова в секундах (по умолчанию: {TARGET_SECONDS})",
    )
    args = parser.parse_args()

    if not -1 < args.x <= 1:
        parser.error("x должно удовлетворять условию -1 < x <= 1")
    if args.n is not None and args.n < 1:
        parser.error("N должно быть положительным")
    if args.repeats < 1:
        parser.error("число повторов должно быть положительным")
    if args.target_seconds <= 0:
        parser.error("целевая длительность должна быть положительной")

    test_algorithm()
    n = args.n if args.n is not None else find_n(args.x, args.target_seconds)
    function = lambda: logarithm_series(args.x, n)
    print(
        f"\nПараметры эксперимента: x = {args.x}, N = {n}, "
        f"повторов = {args.repeats}, целевое время = {args.target_seconds} с"
    )

    wall = measure(function, time.perf_counter_ns, args.repeats)
    print_statistics("time.perf_counter_ns() (прошедшее время)", wall)

    cpu = measure(function, time.process_time_ns, args.repeats)
    print_statistics("time.process_time_ns() (процессорное время)", cpu)


if __name__ == "__main__":
    main()
