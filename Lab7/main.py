"""Запускает и сравнивает три варианта обращения матрицы."""
from __future__ import annotations

import argparse
import importlib
import time
from collections.abc import Callable

import numpy as np


IMPLEMENTATIONS = {
    "python": (
        "python_impl",
        "NumPy без ручной SIMD-векторизации",
    ),
    "cython": ("simd_kernel", "Cython с SSE SIMD"),
    "blas": ("blas_impl", "SciPy BLAS SGEMM"),
}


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
    args = parser.parse_args()

    if args.size < 1 or args.iterations < 1:
        parser.error("--size и --iterations должны быть положительными.")

    matrix = generate_matrix(args.size, args.seed)
    selected = (
        IMPLEMENTATIONS
        if args.method == "all"
        else {args.method: IMPLEMENTATIONS[args.method]}
    )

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
        print(
            f"{description}: N={args.size}, M={args.iterations}, "
            f"время={elapsed:.6f} с, результат={result.shape}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
