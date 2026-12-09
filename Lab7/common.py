"""Shared input validation and initialization for matrix inversion methods."""
from __future__ import annotations

import numpy as np


def prepare_matrix(
    matrix: np.ndarray, iterations: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Validate a matrix and build B and the identity matrix for the series."""
    # The assignment specifies float matrix elements; contiguous float32 data
    # also lets all three implementations use the same numerical precision.
    values = np.asarray(matrix, dtype=np.float32)
    if (
        values.ndim != 2
        or values.shape[0] != values.shape[1]
    ):
        raise ValueError("Матрица должна быть квадратной.")
    if values.shape[0] == 0:
        raise ValueError(
            "Размер матрицы должен быть положительным."
        )
    is_integer = isinstance(iterations, (int, np.integer))
    is_boolean = isinstance(iterations, (bool, np.bool_))
    if not is_integer or is_boolean:
        raise TypeError("Число итераций должно быть целым.")
    if iterations < 1:
        raise ValueError(
            "Число итераций должно быть положительным."
        )
    if not np.isfinite(values).all():
        raise ValueError(
            "Матрица должна содержать только конечные числа."
        )

    # A1 is the maximum absolute column sum; A-infinity is the maximum
    # absolute row sum. Float64 accumulation avoids overflow in the norms.
    column_norm = np.abs(values).sum(axis=0, dtype=np.float64).max()
    row_norm = np.abs(values).sum(axis=1, dtype=np.float64).max()
    scale = column_norm * row_norm
    if scale == 0.0:
        raise ValueError(
            "Нулевая матрица не имеет обратной."
        )

    base = np.ascontiguousarray(values.T / scale, dtype=np.float32)
    identity = np.eye(values.shape[0], dtype=np.float32)
    return np.ascontiguousarray(values), base, identity
