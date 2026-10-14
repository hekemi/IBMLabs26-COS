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
TARGET_SECONDS = 15.0


def test_algorithm() -> None:
    # Пункт 3. Проверка выполняется до начала измерений.
    tests = ((0.0, 10), (0.5, 100), (1.0, 10_000), (-0.5, 100))
    for x, n in tests:
        actual = logarithm_series(x, n)
        expected = math.log1p(x)
        tolerance = 2e-4 if x == 1.0 else 1e-7
        assert math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance)
    print("3. Проверка алгоритма: пройдена")


def find_n(x: float) -> int:
    """Пункт 5. Подбор N для одного вызова длительностью около 15 секунд."""
    probe_n = 100_000
    start = time.perf_counter_ns()
    logarithm_series(x, probe_n)
    probe_time = (time.perf_counter_ns() - start) / 1_000_000_000
    n = max(1, round(probe_n * TARGET_SECONDS / probe_time))
    print(f"5. Подобрано N = {n} (целевая длительность одного вызова: около 15 с)")
    return n


def measure(
    function: Callable[[], float],
    timer: Callable[[], int],
) -> list[float]:
    """Пункты 4 и 6. Прогрев и пять независимых измерений."""
    function()
    results = []
    for _ in range(REPEATS):
        start = timer()
        function()
        results.append((timer() - start) / 1_000_000_000)
    return results


def print_statistics(name: str, values: list[float]) -> None:
    """Пункт 7. Вывод статистики серии измерений."""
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
    args = parser.parse_args()

    if not -1 < args.x <= 1:
        parser.error("x должно удовлетворять условию -1 < x <= 1")
    if args.n is not None and args.n < 1:
        parser.error("N должно быть положительным")

    print("1-2. Алгоритм: вычисление ln(1+x) по степенному ряду")
    test_algorithm()
    n = args.n if args.n is not None else find_n(args.x)
    function = lambda: logarithm_series(args.x, n)
    print(f"\nПараметры эксперимента: x = {args.x}, N = {n}, повторов = {REPEATS}")

    wall = measure(function, time.perf_counter_ns)
    print_statistics("4, 6, 7. time.perf_counter_ns() (прошедшее время)", wall)

    cpu = measure(function, time.process_time_ns)
    print_statistics("4, 6, 7. time.process_time_ns() (процессорное время)", cpu)

    print("\n8. Обоснование погрешности:")
    print("   измеряемый интервал около 15 с, а разрешение таймера — наносекунды.")
    print("   Выполнены прогрев и 5 повторов; оценка берётся по разбросу результатов.")
    print("9. Процессорное время обычно немного меньше прошедшего: оно не включает")
    print("   ожидание планировщика и время, когда процессор занят другими задачами.")


if __name__ == "__main__":
    main()
