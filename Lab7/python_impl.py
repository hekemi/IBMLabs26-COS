"""Matrix inversion series using regular NumPy matrix operations."""
from __future__ import annotations

import numpy as np

from common import prepare_matrix


def invert_series(matrix: np.ndarray, iterations: int) -> np.ndarray:
    """Approximate the inverse with (I + R + ... + R**(M-1)) @ B."""
    values, base, identity = prepare_matrix(matrix, iterations)

    # NumPy performs ordinary high-level matrix operations here; this
    # implementation contains no hand-written SIMD code.
    residual = identity - base @ values
    power = identity.copy()
    series_sum = identity.copy()

    for _ in range(1, iterations):
        power = power @ residual
        series_sum += power

    return series_sum @ base
