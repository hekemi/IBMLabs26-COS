"""Запускает и сравнивает три варианта обращения матрицы."""
from __future__ import annotations

import argparse
import importlib
import time
from collections.abc import Callable
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


IMPLEMENTATIONS = {
    "python": (
        "python_impl",
        "NumPy без ручной SIMD-векторизации",
    ),
    "cython": ("simd_kernel", "Cython с SSE SIMD"),
    "blas": ("blas_impl", "SciPy BLAS SGEMM"),
}


def save_plot(
    results: list[tuple[str, str, float]], size: int, iterations: int, path: Path
) -> None:
    """Сохраняет график времени выполнения выбранных реализаций."""
    path.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(9, 5))
    labels = [description for _, description, _ in results]
    elapsed_times = [elapsed for _, _, elapsed in results]
    bars = axis.bar(labels, elapsed_times)

    axis.set_ylabel("Время выполнения, с")
    axis.set_title(
        f"Сравнение времени обращения матрицы (N={size}, M={iterations})"
    )
    axis.grid(axis="y", linestyle="--", alpha=0.4)
    axis.set_axisbelow(True)
    axis.tick_params(axis="x", labelrotation=15)
    for bar, elapsed in zip(bars, elapsed_times):
        axis.annotate(
            f"{elapsed:.6f}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            ha="center",
            va="bottom",
            xytext=(0, 3),
            textcoords="offset points",
        )

    figure.tight_layout()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def generate_matrix(size: int, seed: int) -> np.ndarray:
    """Создаёт воспроизводимую диагонально доминирующую тестовую матрицу float32."""
    generator = np.random.default_rng(seed)
    matrix = generator.uniform(-0.01, 0.01, (size, size)).astype(np.float32)
    # Диагональное преобладание обеспечивает невырожденность матрицы и ограниченность ряда.
    matrix[np.diag_indices(size)] += np.float32(1.0)
    return matrix


def load_implementation(name: str) -> Callable:
    """Импортирует выбранный модуль и возвращает функцию обращения матрицы."""
    module_name, _ = IMPLEMENTATIONS[name]
    module = importlib.import_module(module_name)
    return module.invert_series


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Сравнение реализаций обращения матрицы по ряду."
    )
    parser.add_argument(
        "--method",
        choices=(*IMPLEMENTATIONS, "all"),
        default="all",
        help="вариант вычислений (по умолчанию: все три)",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=2048,
        help="размер N матрицы",
    )
    parser.add_argument(
        "--iterations", type=int, default=10, help="число членов ряда M"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=7,
        help="начальное значение ГПСЧ",
    )
    parser.add_argument(
        "--plot",
        type=Path,
        default=Path(__file__).resolve().with_name("results.png"),
        help="путь для PNG-графика времени (по умолчанию: results.png рядом с main.py)",
    )
    args = parser.parse_args()

    if args.size < 1 or args.iterations < 1:
        parser.error("--size и --iterations должны быть положительными.")

    matrix = generate_matrix(args.size, args.seed)
    selected = (
        IMPLEMENTATIONS
        if args.method == "all"
        else {args.method: IMPLEMENTATIONS[args.method]}
    )
    results: list[tuple[str, str, float]] = []

    for name, (_, description) in selected.items():
        try:
            invert_series = load_implementation(name)
        except ImportError as error:
            message = (
                f"Не удалось загрузить вариант {name}: {error}. "
                "Установите зависимости и соберите расширение "
                "Cython согласно README.md."
            )
            parser.error(message)

        started = time.perf_counter()
        result = invert_series(matrix, args.iterations)
        elapsed = time.perf_counter() - started
        results.append((name, description, elapsed))
        print(
            f"{description}: N={args.size}, M={args.iterations}, "
            f"время={elapsed:.6f} с, результат={result.shape}"
        )

    save_plot(results, args.size, args.iterations, args.plot)
    print(f"График: {args.plot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
