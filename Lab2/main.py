# Бенчмарк ядра Cython для 2D-интегрирования по формуле Симпсона (вариант 3 лабораторной работы).

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path


OPTIMIZATIONS = ("-O0", "-O1", "-O2", "-O3", "-Os", "-Ofast", "-Og")
REPEATS = 5
TARGET_SECONDS = 30.0
EXACT_VALUE = 2.0 * (math.e - 1.0)


@dataclass(frozen=True)
class Measurement:
    optimization: str
    n: int
    values: tuple[float, ...]

    @property
    def mean(self) -> float:
        return statistics.mean(self.values)

    @property
    def median(self) -> float:
        return statistics.median(self.values)

    @property
    def standard_deviation(self) -> float:
        return statistics.stdev(self.values) if len(self.values) > 1 else 0.0


def even_n(value: int) -> int:
    return max(2, value + value % 2)


def python_simpson(n: int) -> float:
    # Эталонная реализация используется только для проверки корректности.
    h = math.pi / n
    k = 1.0 / n
    total = 0.0
    for i in range(n + 1):
        wx = 1 if i in (0, n) else 2 if i % 2 == 0 else 4
        for j in range(n + 1):
            wy = 1 if j in (0, n) else 2 if j % 2 == 0 else 4
            total += wx * wy * math.sin(i * h) * math.exp(j * k)
    return total * h * k / 9.0


def check_algorithm() -> None:
    from compute_kernel import simpson_2d # type: ignore

    for n in (2, 4, 10, 50):
        expected = python_simpson(n)
        actual = simpson_2d(n)
        if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
            raise AssertionError(f"N={n}: {actual} != {expected}")
    if not math.isclose(simpson_2d(100), EXACT_VALUE, rel_tol=1e-8):
        raise AssertionError("Результат по формуле Симпсона не сходится к точному интегралу")


def build(extension_dir: Path, optimization: str) -> None:
    for path in extension_dir.glob("compute_kernel*.so"):
        path.unlink()
    shutil.rmtree(extension_dir / "build", ignore_errors=True)
    environment = os.environ.copy()
    environment["GCC_OPT_FLAG"] = optimization
    environment["CC"] = shutil.which("gcc") or "gcc"
    environment["CXX"] = shutil.which("g++") or "g++"
    subprocess.run(
        [sys.executable, "setup.py", "build_ext", "--inplace"],
        cwd=extension_dir,
        env=environment,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def calibrate_n(target_seconds: float, probe_n: int) -> int:
    from compute_kernel import simpson_2d  # type: ignore

    start = time.perf_counter()
    simpson_2d(probe_n)
    elapsed = time.perf_counter() - start
    estimate = probe_n * math.sqrt(target_seconds / max(elapsed, 1e-9))
    return even_n(max(probe_n, math.ceil(estimate)))


def measure(optimization: str, n: int, repeats: int) -> Measurement:
    code = """
import json
import sys
import time
from compute_kernel import simpson_2d
n, repeats = map(int, sys.argv[1:3])
simpson_2d(n)
values = []
for _ in range(repeats):
    start = time.perf_counter()
    simpson_2d(n)
    values.append(time.perf_counter() - start)
print(json.dumps(values))
"""
    completed = subprocess.run(
        [sys.executable, "-c", code, str(n), str(repeats)],
        cwd=Path(__file__).resolve().parent,
        check=True,
        capture_output=True,
        text=True,
    )
    return Measurement(optimization, n, tuple(json.loads(completed.stdout)))


def write_csv(results: list[Measurement], baseline: dict[int, float], destination: Path) -> None:
    destination.write_text(
        "optimization,n,mean,median,stdev,speedup\n"
        + "".join(
            f"{item.optimization},{item.n},{item.mean:.9f},{item.median:.9f},"
            f"{item.standard_deviation:.9f},"
            f"{baseline[item.n] / item.median:.6f}\n"
            for item in results
        ),
        encoding="utf-8",
    )


def write_plots(results: list[Measurement], destination: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib недоступен; графики пропускаются", file=sys.stderr)
        return
    by_n = {n: [item for item in results if item.n == n] for n in sorted({r.n for r in results})}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for n, items in by_n.items():
        axes[0].plot([item.optimization for item in items], [item.median for item in items], marker="o", label=f"N={n}")
    axes[0].set(xlabel="Уровень оптимизации GCC", ylabel="Медианное время (с)", title="Время по уровням оптимизации")
    axes[0].legend()
    for optimization in OPTIMIZATIONS:
        items = [item for item in results if item.optimization == optimization]
        axes[1].plot([item.n for item in items], [item.median for item in items], marker="o", label=optimization)
    axes[1].set(xlabel="N", ylabel="Медианное время (с)", title="Время по размерам сетки")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n-base", type=int, help="чётный базовый размер N; пропускает калибровку")
    parser.add_argument("--target-seconds", type=float, default=TARGET_SECONDS)
    parser.add_argument("--repeats", type=int, default=REPEATS)
    parser.add_argument("--probe-n", type=int, default=1000)
    parser.add_argument("--quick", action="store_true", help="использовать малый проверочный N")
    parser.add_argument("--output", type=Path, default=Path("lab2_results.csv"))
    args = parser.parse_args()
    if args.repeats < 1 or args.target_seconds <= 0:
        parser.error("число повторений и целевое время должны быть положительными")

    root = Path(__file__).resolve().parent
    os.chdir(root)
    gcc_version = subprocess.run(
        ["gcc", "--version"], check=True, capture_output=True, text=True
    ).stdout.splitlines()[0]
    print(
        f"Система: {platform.platform()}; процессор: {platform.processor() or 'неизвестно'}; "
        f"{gcc_version}"
    )
    build(root, "-O0")
    check_algorithm()
    n_base = even_n(args.n_base or (200 if args.quick else calibrate_n(args.target_seconds, args.probe_n)))
    sizes = (even_n(n_base // 2), n_base, even_n(3 * n_base // 2))
    print(f"N_base={n_base}; размеры сетки={sizes}; точный интеграл={EXACT_VALUE:.12f}")

    results: list[Measurement] = []
    for optimization in OPTIMIZATIONS:
        print(f"\nСборка {optimization}")
        build(root, optimization)
        for n in sizes:
            item = measure(optimization, n, args.repeats)
            results.append(item)
            print(
                f"{optimization:>5} N={n:>8}: медиана={item.median:.6f}с "
                f"среднее={item.mean:.6f}с стд={item.standard_deviation:.6f}с"
            )
    baseline = {n: next(item.median for item in results if item.optimization == "-O0" and item.n == n) for n in sizes}
    write_csv(results, baseline, root / args.output)
    write_plots(results, root / "lab2_results.png")
    print(f"\nРезультаты сохранены в {args.output} и lab2_results.png")


if __name__ == "__main__":
    main()
