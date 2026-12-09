"""Точечные тесты трёх реализаций обращения матрицы."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
import numpy as np

matplotlib.use("Agg")

LAB_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIRECTORY))

from blas_impl import invert_series as invert_blas  # noqa: E402
from common import prepare_matrix  # noqa: E402
from main import save_plot  # noqa: E402
from python_impl import invert_series as invert_python  # noqa: E402


SIMD_AVAILABLE = importlib.util.find_spec("simd_kernel") is not None
if SIMD_AVAILABLE:
    from simd_kernel import invert_series as invert_simd  # noqa: E402


class MatrixSeriesTests(unittest.TestCase):
    def test_saves_timing_plot(self):
        with TemporaryDirectory() as directory:
            plot_path = Path(directory) / "nested" / "results.png"
            save_plot(
                [
                    ("python", "NumPy", 0.25),
                    ("blas", "SciPy BLAS", 0.1),
                ],
                16,
                3,
                plot_path,
            )

            self.assertTrue(plot_path.is_file())
            self.assertGreater(plot_path.stat().st_size, 0)

    def test_variants_match_direct_series_for_small_matrix(self):
        matrix = np.array([[4.0, 1.0], [2.0, 3.0]], dtype=np.float32)
        iterations = 5
        values, base, identity = prepare_matrix(matrix, iterations)
        residual = identity - base @ values
        power = identity.copy()
        total = identity.copy()
        for _ in range(1, iterations):
            power = power @ residual
            total += power
        expected = total @ base

        self.assertTrue(
            np.allclose(invert_python(matrix, iterations), expected, atol=1e-6)
        )
        self.assertTrue(
            np.allclose(invert_blas(matrix, iterations), expected, atol=1e-6)
        )
        if SIMD_AVAILABLE:
            self.assertTrue(
                np.allclose(invert_simd(matrix, iterations), expected, atol=1e-6)
            )

    def test_sse_handles_column_count_not_divisible_by_four(self):
        if not SIMD_AVAILABLE:
            self.skipTest("Cython SIMD extension has not been built")
        matrix = np.array(
            [[3.0, 0.1, 0.0], [0.2, 2.0, 0.1], [0.0, 0.3, 1.5]],
            dtype=np.float32,
        )
        self.assertTrue(
            np.allclose(
                invert_simd(matrix, 4), invert_python(matrix, 4), atol=1e-6
            )
        )

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            invert_python(np.ones((2, 3), dtype=np.float32), 2)
        with self.assertRaises(ValueError):
            invert_python(np.zeros((2, 2), dtype=np.float32), 2)
        with self.assertRaises(ValueError):
            invert_python(np.eye(2, dtype=np.float32), 0)


if __name__ == "__main__":
    unittest.main()
