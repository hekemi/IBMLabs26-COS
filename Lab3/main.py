from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path


OPTIMIZATIONS = ("-O0", "-O2", "-O3")


@dataclass(frozen=True)
class Measurement:
    optimization: str
    n: int
    values: tuple[float, ...]

    @property
    def median(self) -> float:
        return sorted(self.values)[len(self.values) // 2]

    @property
    def mean(self) -> float:
        return sum(self.values) / len(self.values)


def check_algorithm(logarithm_series) -> None:
    tests = ((0.0, 10), (0.5, 100), (1.0, 10_000), (-0.5, 100))
    for x, n in tests:
        actual = logarithm_series(x, n)
        expected = math.log1p(x)
        tolerance = 2e-4 if x == 1.0 else 1e-7
        if not math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance):
            raise AssertionError(f"x={x}, n={n}: {actual} != {expected}")


def build(extension_dir: Path, optimization: str) -> None:
    for path in extension_dir.glob("series_kernel*.so"):
        path.unlink()
    shutil.rmtree(extension_dir / "build", ignore_errors=True)
    environment = os.environ.copy()
    environment["GCC_OPT_FLAG"] = optimization
    subprocess.run(
        [sys.executable, "setup.py", "build_ext", "--inplace"],
        cwd=extension_dir,
        env=environment,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def load_kernel():
    from series_kernel import logarithm_series

    return logarithm_series


def measure(logarithm_series, x: float, n: int, repeats: int) -> Measurement:
    function = lambda: logarithm_series(x, n)
    function()
    values = []
    for _ in range(repeats):
        start = time.perf_counter()
        function()
        values.append(time.perf_counter() - start)
    return Measurement("", n, tuple(values))


def write_plots(results: list[Measurement], destination: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib недоступен; графики пропускаются", file=sys.stderr)
        return

    by_n = {n: [item for item in results if item.n == n] for n in sorted({item.n for item in results})}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for n, items in by_n.items():
        axes[0].plot(
            [item.optimization for item in items],
            [item.median for item in items],
            marker="o",
            label=f"N={n}",
        )
    axes[0].set(
        xlabel="Уровень оптимизации GCC",
        ylabel="Медианное время (с)",
        title="Время по уровням оптимизации",
    )
    axes[0].legend()
    for optimization in OPTIMIZATIONS:
        items = [item for item in results if item.optimization == optimization]
        axes[1].plot(
            [item.n for item in items],
            [item.median for item in items],
            marker="o",
            label=optimization,
        )
    axes[1].set(xlabel="N", ylabel="Медианное время (с)", title="Время по размерам ряда")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Лабораторная работа №3: анализ реализации ряда ln(1+x)"
    )
    parser.add_argument("--x", type=float, default=1.0)
    parser.add_argument("--n", type=int, default=10_000)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--output", type=Path, default=Path("lab3_results.png"))
    args = parser.parse_args()

    if not -1 < args.x <= 1:
        parser.error("x должно удовлетворять условию -1 < x <= 1")
    if args.n < 1 or args.repeats < 1:
        parser.error("n и repeats должны быть положительными")

    root = Path(__file__).resolve().parent
    sizes = (max(1, args.n // 2), args.n, args.n * 2)
    results = []
    for optimization in OPTIMIZATIONS:
        print(f"\nСборка {optimization}")
        build(root, optimization)
        logarithm_series = load_kernel()
        check_algorithm(logarithm_series)
        for n in sizes:
            item = measure(logarithm_series, args.x, n, args.repeats)
            results.append(Measurement(optimization, n, item.values))
            print(
                f"{optimization:>3} N={n:>8}: "
                f"медиана={item.median:.6f} с, среднее={item.mean:.6f} с"
            )

    write_plots(results, root / args.output)
    print(f"\nГрафики сохранены в {root / args.output}")


if __name__ == "__main__":
    main()