"""Matrix inversion series using SciPy's optimized single-precision BLAS."""
from __future__ import annotations

import numpy as np
from scipy.linalg.blas import get_blas_funcs

from common import prepare_matrix


def invert_series(matrix: np.ndarray, iterations: int) -> np.ndarray:
    """Approximate the inverse using BLAS SGEMM for every matrix product."""
    values, base, identity = prepare_matrix(matrix, iterations)
    # SGEMM expects Fortran-friendly arrays; doing the conversion once avoids
    # repeatedly converting operands inside the series loop.
    multiply = get_blas_funcs("gemm", (values,))
    values_f = np.asfortranarray(values)
    base_f = np.asfortranarray(base)
    identity_f = np.asfortranarray(identity)

    residual = identity_f - multiply(1.0, base_f, values_f)
    power = identity_f.copy(order="F")
    series_sum = identity_f.copy(order="F")

    for _ in range(1, iterations):
        power = multiply(1.0, power, residual)
        series_sum += power

    return np.asarray(
        multiply(1.0, series_sum, base_f), dtype=np.float32, order="C"
    )
