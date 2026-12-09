"""Обращение матрицы рядом с помощью стандартных операций NumPy."""
from __future__ import annotations

import numpy as np

from common import prepare_matrix


def invert_series(matrix: np.ndarray, iterations: int) -> np.ndarray:
    """Приближённо обращает матрицу по формуле (I + R + ... + R**(M-1)) @ B."""
    values, base, identity = prepare_matrix(matrix, iterations)

    # Здесь используются стандартные высокоуровневые операции NumPy;
    # собственный SIMD-код в этой реализации не написан.
    residual = identity - base @ values
    power = identity.copy()
    series_sum = identity.copy()

    for _ in range(1, iterations):
        power = power @ residual
        series_sum += power

    return series_sum @ base
