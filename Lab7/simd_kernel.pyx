# cython: boundscheck=False, wraparound=False, cdivision=True

"""Cython wrapper for an SSE implementation of single-precision GEMM."""

import numpy as np
cimport numpy as cnp


cdef extern from *:
    """
    #include <stddef.h>
    #include <xmmintrin.h>

    /* Multiply row-major square matrices, vectorizing four output columns. */
    static int simd_matmul(const float *a, const float *b, float *out, int n) {
        int i, j, k;
        for (i = 0; i < n; ++i) {
            for (j = 0; j + 4 <= n; j += 4) {
                __m128 sum = _mm_setzero_ps();
                for (k = 0; k < n; ++k) {
                    __m128 left = _mm_set1_ps(a[(size_t)i * n + k]);
                    __m128 right = _mm_loadu_ps(b + (size_t)k * n + j);
                    sum = _mm_add_ps(sum, _mm_mul_ps(left, right));
                }
                _mm_storeu_ps(out + (size_t)i * n + j, sum);
            }
            for (; j < n; ++j) {
                float sum = 0.0f;
                for (k = 0; k < n; ++k) {
                    sum += a[(size_t)i * n + k] * b[(size_t)k * n + j];
                }
                out[(size_t)i * n + j] = sum;
            }
        }
        return 0;
    }
    """
    int simd_matmul(
        const float* a, const float* b, float* out, int n
    ) noexcept nogil


cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] _matmul(
    cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] left,
    cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] right,
):
    cdef int size = left.shape[0]
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] result = np.empty(
        (size, size), dtype=np.float32
    )

    with nogil:
        simd_matmul(
            <const float*>left.data,
            <const float*>right.data,
            <float*>result.data,
            size,
        )
    return result


def invert_series(matrix, iterations):
    """Approximate the inverse with the series, using explicit SSE SIMD."""
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] values
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] base
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] identity
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] residual
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] power
    cdef cnp.ndarray[cnp.float32_t, ndim=2, mode="c"] series_sum
    cdef int index

    # Import locally so this extension uses the exact same validation and
    # scaling rule as the Python and BLAS implementations.
    from common import prepare_matrix

    values, base, identity = prepare_matrix(matrix, iterations)
    residual = identity - _matmul(base, values)
    power = identity.copy()
    series_sum = identity.copy()

    for index in range(1, iterations):
        power = _matmul(power, residual)
        series_sum += power

    return _matmul(series_sum, base)
